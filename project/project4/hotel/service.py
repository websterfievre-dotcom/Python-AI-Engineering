"""Casos de uso e regras de negócio do hotel."""
import re
from collections.abc import Callable
from dataclasses import replace
from datetime import date
from decimal import Decimal, InvalidOperation

from .models import (
    ConflictError, Guest, NotFoundError, Reservation, ReservationStatus,
    Room, Stay, ValidationError,
)
from .repository import SQLiteRepository, Session


class HotelService:
    def __init__(self, repository: SQLiteRepository, today: Callable[[], date] = date.today) -> None:
        self.repository = repository
        self._today = today

    @staticmethod
    def _positive(value: int, label: str) -> None:
        if type(value) is not int or not 1 <= value <= 1_000_000:
            raise ValidationError(f"{label}: informe um inteiro positivo até 1.000.000.")

    def _current_or_future(self, stay: Stay) -> None:
        if stay.arrival < self._today():
            raise ValidationError("A chegada não pode estar no passado.")

    @staticmethod
    def _reservation(db: Session, reservation_id: int) -> Reservation:
        reservation = db.get_reservation(reservation_id)
        if reservation is None:
            raise NotFoundError("Reserva não encontrada.")
        return reservation

    def register_guest(self, name: str, email: str) -> Guest:
        name, email = name.strip(), email.strip().lower()
        if not name or len(name) > 100:
            raise ValidationError("Informe um nome de até 100 caracteres.")
        if len(email) > 254 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            raise ValidationError("Informe um e-mail válido.")
        with self.repository.session(write=True) as db:
            if db.guest_by_email(email):
                raise ConflictError("Já existe um hóspede com esse e-mail.")
            return db.add_guest(name, email)

    def register_room(self, number: str, category: str, capacity: int, nightly_rate: str) -> Room:
        number, category = number.strip().upper(), category.strip()
        if not re.fullmatch(r"[A-Z0-9-]{1,12}", number) or not category or len(category) > 60:
            raise ValidationError("Informe o número e a categoria do quarto.")
        self._positive(capacity, "Capacidade")
        try:
            amount = Decimal(nightly_rate.replace(",", "."))
            if not amount.is_finite() or not 0 < amount <= Decimal("1000000"):
                raise InvalidOperation
            cents = amount * 100
            if cents != cents.to_integral_value():
                raise InvalidOperation
        except InvalidOperation:
            raise ValidationError("Informe uma diária positiva com até duas casas decimais.") from None
        room = Room(number, category, capacity, int(cents))
        with self.repository.session(write=True) as db:
            if db.get_room(number):
                raise ConflictError("Já existe um quarto com esse número.")
            return db.add_room(room)

    def list_guests(self) -> list[Guest]:
        with self.repository.session() as db:
            return db.list_guests()

    def list_rooms(self) -> list[Room]:
        with self.repository.session() as db:
            return db.list_rooms()

    def availability(self, stay: Stay, party_size: int) -> list[Room]:
        self._current_or_future(stay)
        self._positive(party_size, "Quantidade de hóspedes")
        with self.repository.session() as db:
            return db.available_rooms(stay, party_size)

    def reserve(self, guest_id: int, room_number: str, stay: Stay, party_size: int) -> Reservation:
        self._current_or_future(stay)
        self._positive(party_size, "Quantidade de hóspedes")
        with self.repository.session(write=True) as db:
            if db.get_guest(guest_id) is None:
                raise NotFoundError("Hóspede não encontrado.")
            room = db.get_room(room_number.strip().upper())
            if room is None:
                raise NotFoundError("Quarto não encontrado.")
            if party_size > room.capacity:
                raise ValidationError("Quantidade de hóspedes excede a capacidade do quarto.")
            if db.has_overlap(room.number, stay):
                raise ConflictError("O quarto já está reservado durante parte desse período.")
            return db.add_reservation(guest_id, room, stay, party_size)

    def reschedule(self, reservation_id: int, stay: Stay) -> Reservation:
        self._current_or_future(stay)
        with self.repository.session(write=True) as db:
            reservation = self._reservation(db, reservation_id)
            reservation.require_status(ReservationStatus.RESERVED)
            if db.has_overlap(reservation.room_number, stay, exclude_id=reservation.id):
                raise ConflictError("O quarto já está reservado durante parte desse período.")
            db.reschedule(reservation_id, stay)
            return replace(reservation, stay=stay)

    def get_reservation(self, reservation_id: int) -> Reservation:
        with self.repository.session() as db:
            return self._reservation(db, reservation_id)

    def list_reservations(self, status: ReservationStatus | None = None) -> list[Reservation]:
        with self.repository.session() as db:
            return db.list_reservations(status)

    def cancel(self, reservation_id: int) -> Reservation:
        return self._change_status(reservation_id, ReservationStatus.RESERVED, ReservationStatus.CANCELLED)

    def check_in(self, reservation_id: int) -> Reservation:
        return self._change_status(
            reservation_id, ReservationStatus.RESERVED, ReservationStatus.CHECKED_IN
        )

    def check_out(self, reservation_id: int) -> Reservation:
        return self._change_status(
            reservation_id, ReservationStatus.CHECKED_IN, ReservationStatus.CHECKED_OUT
        )

    def _change_status(
        self, reservation_id: int, expected: ReservationStatus, target: ReservationStatus
    ) -> Reservation:
        with self.repository.session(write=True) as db:
            reservation = self._reservation(db, reservation_id)
            reservation.require_status(expected)
            today = self._today()
            if target == ReservationStatus.CHECKED_IN:
                if not reservation.stay.arrival <= today < reservation.stay.departure:
                    raise ConflictError("O check-in deve ocorrer durante a estadia prevista.")
                if db.room_is_occupied(reservation.room_number):
                    raise ConflictError("O hóspede anterior ainda não fez check-out.")
            if target == ReservationStatus.CHECKED_OUT and today < reservation.stay.departure:
                raise ConflictError("Neste projeto, o check-out começa no dia previsto de saída.")
            db.set_status(reservation_id, target)
            return replace(reservation, status=target)
