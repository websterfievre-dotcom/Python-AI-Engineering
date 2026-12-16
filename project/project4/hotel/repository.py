"""Persistência SQLite. Cada operação do serviço usa uma unidade de trabalho."""
import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import Iterator

from .models import Guest, Reservation, ReservationStatus, Room, Stay

SCHEMA = """
CREATE TABLE IF NOT EXISTS guests (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS rooms (
    number TEXT PRIMARY KEY,
    category TEXT NOT NULL,
    capacity INTEGER NOT NULL CHECK (capacity > 0),
    nightly_cents INTEGER NOT NULL CHECK (nightly_cents > 0)
);
CREATE TABLE IF NOT EXISTS reservations (
    id INTEGER PRIMARY KEY,
    guest_id INTEGER NOT NULL REFERENCES guests(id),
    room_number TEXT NOT NULL REFERENCES rooms(number),
    arrival TEXT NOT NULL,
    departure TEXT NOT NULL CHECK (departure > arrival),
    party_size INTEGER NOT NULL CHECK (party_size > 0),
    nightly_cents INTEGER NOT NULL CHECK (nightly_cents > 0),
    status TEXT NOT NULL CHECK (
        status IN ('reserved', 'checked_in', 'checked_out', 'cancelled')
    )
);
CREATE INDEX IF NOT EXISTS ix_reservation_room_dates
ON reservations (room_number, status, arrival, departure);
"""

# A data de saída é exclusiva: uma saída e uma entrada no mesmo dia são válidas.
OVERLAP = """
    b.room_number = r.number
    AND b.status IN ('reserved', 'checked_in')
    AND b.arrival < ? AND b.departure > ?
"""


class SQLiteRepository:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def initialize(self) -> None:
        with self.session(write=True) as db:
            # O schema é fixo e não contém dados fornecidos pelo usuário.
            for statement in SCHEMA.split(";"):
                if statement.strip():
                    db.connection.execute(statement)

    @contextmanager
    def session(self, *, write: bool = False) -> Iterator["Session"]:
        connection = sqlite3.connect(self.path, timeout=5, isolation_level=None)
        connection.row_factory = sqlite3.Row
        try:
            connection.execute("PRAGMA foreign_keys = ON")
            # Reserva a escrita antes de verificar disponibilidade, evitando que
            # duas operações gravem reservas conflitantes simultaneamente.
            connection.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            yield Session(connection)
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
        finally:
            connection.close()


class Session:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self.connection = connection

    def get_guest(self, guest_id: int) -> Guest | None:
        row = self.connection.execute("SELECT * FROM guests WHERE id = ?", (guest_id,)).fetchone()
        return Guest(**dict(row)) if row else None

    def guest_by_email(self, email: str) -> Guest | None:
        row = self.connection.execute("SELECT * FROM guests WHERE email = ?", (email,)).fetchone()
        return Guest(**dict(row)) if row else None

    def add_guest(self, name: str, email: str) -> Guest:
        cursor = self.connection.execute("INSERT INTO guests(name, email) VALUES (?, ?)", (name, email))
        return Guest(cursor.lastrowid, name, email)

    def list_guests(self) -> list[Guest]:
        return [Guest(**dict(row)) for row in self.connection.execute(
            "SELECT * FROM guests ORDER BY id"
        )]

    def get_room(self, number: str) -> Room | None:
        row = self.connection.execute("SELECT * FROM rooms WHERE number = ?", (number,)).fetchone()
        return Room(**dict(row)) if row else None

    def add_room(self, room: Room) -> Room:
        self.connection.execute(
            "INSERT INTO rooms(number, category, capacity, nightly_cents) VALUES (?, ?, ?, ?)",
            (room.number, room.category, room.capacity, room.nightly_cents),
        )
        return room

    def list_rooms(self) -> list[Room]:
        return [Room(**dict(row)) for row in self.connection.execute(
            "SELECT * FROM rooms ORDER BY number"
        )]

    def available_rooms(self, stay: Stay, party_size: int) -> list[Room]:
        rows = self.connection.execute(
            f"""SELECT r.* FROM rooms r WHERE r.capacity >= ?
                 AND NOT EXISTS (SELECT 1 FROM reservations b WHERE {OVERLAP})
                 ORDER BY r.number""",
            (party_size, stay.departure.isoformat(), stay.arrival.isoformat()),
        )
        return [Room(**dict(row)) for row in rows]

    def room_is_occupied(self, room_number: str) -> bool:
        return self.connection.execute(
            "SELECT 1 FROM reservations WHERE room_number = ? AND status = 'checked_in' LIMIT 1",
            (room_number,),
        ).fetchone() is not None

    def has_overlap(self, room_number: str, stay: Stay, *, exclude_id: int = 0) -> bool:
        return self.connection.execute(
            f"""SELECT 1 FROM rooms r JOIN reservations b ON {OVERLAP}
                 WHERE r.number = ? AND b.id != ? LIMIT 1""",
            (stay.departure.isoformat(), stay.arrival.isoformat(), room_number, exclude_id),
        ).fetchone() is not None

    @staticmethod
    def _reservation(row: sqlite3.Row) -> Reservation:
        return Reservation(
            row["id"], row["guest_id"], row["room_number"],
            Stay(date.fromisoformat(row["arrival"]), date.fromisoformat(row["departure"])),
            row["party_size"], row["nightly_cents"], ReservationStatus(row["status"]),
        )

    def get_reservation(self, reservation_id: int) -> Reservation | None:
        row = self.connection.execute(
            "SELECT * FROM reservations WHERE id = ?", (reservation_id,)
        ).fetchone()
        return self._reservation(row) if row else None

    def list_reservations(self, status: ReservationStatus | None = None) -> list[Reservation]:
        if status is None:
            rows = self.connection.execute("SELECT * FROM reservations ORDER BY arrival, id")
        else:
            rows = self.connection.execute(
                "SELECT * FROM reservations WHERE status = ? ORDER BY arrival, id", (status.value,)
            )
        return [self._reservation(row) for row in rows]

    def add_reservation(self, guest_id: int, room: Room, stay: Stay, party_size: int) -> Reservation:
        status = ReservationStatus.RESERVED
        cursor = self.connection.execute(
            """INSERT INTO reservations
               (guest_id, room_number, arrival, departure, party_size, nightly_cents, status)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (guest_id, room.number, stay.arrival.isoformat(), stay.departure.isoformat(),
             party_size, room.nightly_cents, status.value),
        )
        return Reservation(cursor.lastrowid, guest_id, room.number, stay, party_size,
                           room.nightly_cents, status)

    def reschedule(self, reservation_id: int, stay: Stay) -> None:
        self.connection.execute(
            "UPDATE reservations SET arrival = ?, departure = ? WHERE id = ?",
            (stay.arrival.isoformat(), stay.departure.isoformat(), reservation_id),
        )

    def set_status(self, reservation_id: int, status: ReservationStatus) -> None:
        self.connection.execute(
            "UPDATE reservations SET status = ? WHERE id = ?", (status.value, reservation_id)
        )
