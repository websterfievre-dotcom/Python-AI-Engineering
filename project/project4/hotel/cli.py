"""Interface de linha de comando. A regra de negócio fica no serviço."""
import argparse
import sqlite3
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from .models import ConflictError, HotelError, Reservation, ReservationStatus, Room, Stay
from .repository import SQLiteRepository
from .service import HotelService


def iso_date(raw: str) -> date:
    try:
        result = date.fromisoformat(raw)
        if result.isoformat() != raw:
            raise ValueError
        return result
    except ValueError:
        raise argparse.ArgumentTypeError("Use AAAA-MM-DD.") from None


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Sistema de reservas de hotel.")
    parser.add_argument("--db", type=Path, default=Path("hotel.sqlite3"),
                        help="Arquivo SQLite (padrão: hotel.sqlite3).")
    commands = parser.add_subparsers(dest="command", required=True)

    room = commands.add_parser("add-room", help="Cadastrar quarto.")
    room.add_argument("number")
    room.add_argument("category")
    room.add_argument("capacity", type=int)
    room.add_argument("nightly_rate")

    guest = commands.add_parser("add-guest", help="Cadastrar hóspede.")
    guest.add_argument("name")
    guest.add_argument("email")
    commands.add_parser("guests", help="Listar hóspedes.")
    commands.add_parser("rooms", help="Listar quartos.")

    def dates(command: argparse.ArgumentParser) -> None:
        command.add_argument("arrival", type=iso_date)
        command.add_argument("departure", type=iso_date)

    available = commands.add_parser("available", help="Buscar quartos disponíveis.")
    dates(available)
    available.add_argument("--people", type=int, default=1)

    reserve = commands.add_parser("reserve", help="Criar reserva.")
    reserve.add_argument("guest_id", type=int)
    reserve.add_argument("room_number")
    dates(reserve)
    reserve.add_argument("--people", type=int, default=1)

    change = commands.add_parser("reschedule", help="Remarcar reserva.")
    change.add_argument("reservation_id", type=int)
    dates(change)

    listing = commands.add_parser("reservations", help="Listar reservas.")
    listing.add_argument("--status", choices=[status.value for status in ReservationStatus])
    for name, help_text in (
        ("show", "Consultar uma reserva."), ("cancel", "Cancelar reserva."),
        ("check-in", "Registrar chegada."), ("check-out", "Registrar saída."),
    ):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("reservation_id", type=int)

    commands.add_parser("demo", help="Demonstrar o fluxo em um banco temporário.")
    return parser


def print_room(room: Room) -> None:
    price = Decimal(room.nightly_cents) / 100
    print(f"Quarto {room.number} | {room.category} | até {room.capacity} | diária {price:.2f}")


def print_reservation(reservation: Reservation) -> None:
    stay = reservation.stay
    print(
        f"Reserva #{reservation.id} | quarto {reservation.room_number} | "
        f"hóspede #{reservation.guest_id} | {stay.arrival} a {stay.departure} | "
        f"{reservation.party_size} pessoa(s) | {stay.nights} noite(s) | "
        f"total {reservation.total:.2f} | {reservation.status.value}"
    )


def demo() -> None:
    """O relógio e o banco da demonstração são independentes do usuário."""
    first_day = date.today()
    current_day = first_day
    period = Stay(first_day, first_day + timedelta(days=2))
    with TemporaryDirectory(prefix="hotel-demo-") as folder:
        repository = SQLiteRepository(Path(folder) / "demo.sqlite3")
        repository.initialize()
        hotel = HotelService(repository, today=lambda: current_day)
        room = hotel.register_room("101", "Duplo", 2, "149.90")
        guest = hotel.register_guest("Hóspede Exemplo", "hospede@example.com")
        print_room(room)
        booking = hotel.reserve(guest.id, room.number, period, 2)
        print_reservation(booking)
        try:
            hotel.reserve(guest.id, room.number, period, 1)
        except ConflictError as exc:
            print(f"Segunda reserva recusada: {exc}")
        print_reservation(hotel.check_in(booking.id))
        current_day = period.departure
        print_reservation(hotel.check_out(booking.id))


def run(args: argparse.Namespace, hotel: HotelService) -> None:
    command = args.command
    if command == "add-room":
        print_room(hotel.register_room(args.number, args.category, args.capacity, args.nightly_rate))
    elif command == "add-guest":
        guest = hotel.register_guest(args.name, args.email)
        print(f"Hóspede #{guest.id} | {guest.name} | {guest.email}")
    elif command == "guests":
        guests = hotel.list_guests()
        if not guests:
            print("Nenhum hóspede cadastrado.")
        for guest in guests:
            print(f"Hóspede #{guest.id} | {guest.name} | {guest.email}")
    elif command in ("rooms", "available"):
        rooms = (hotel.list_rooms() if command == "rooms" else
                 hotel.availability(Stay(args.arrival, args.departure), args.people))
        if not rooms:
            print("Nenhum quarto encontrado.")
        for room in rooms:
            print_room(room)
    elif command == "reserve":
        print_reservation(hotel.reserve(args.guest_id, args.room_number,
                                        Stay(args.arrival, args.departure), args.people))
    elif command == "reschedule":
        print_reservation(hotel.reschedule(args.reservation_id, Stay(args.arrival, args.departure)))
    elif command == "reservations":
        status = ReservationStatus(args.status) if args.status else None
        reservations = hotel.list_reservations(status)
        if not reservations:
            print("Nenhuma reserva encontrada.")
        for reservation in reservations:
            print_reservation(reservation)
    else:
        operations = {"show": hotel.get_reservation, "cancel": hotel.cancel,
                      "check-in": hotel.check_in, "check-out": hotel.check_out}
        print_reservation(operations[command](args.reservation_id))


def main(argv: list[str] | None = None) -> int:
    args = make_parser().parse_args(argv)
    try:
        if args.command == "demo":
            demo()
        else:
            repository = SQLiteRepository(args.db)
            repository.initialize()
            run(args, HotelService(repository))
        return 0
    except HotelError as exc:
        print(f"Erro: {exc}")
        return 1
    except sqlite3.Error:
        print("Erro ao acessar o SQLite. Confira o caminho do banco e tente novamente.")
        return 1
