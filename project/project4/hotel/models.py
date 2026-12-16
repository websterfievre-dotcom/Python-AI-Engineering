"""Objetos de domínio e regras que não dependem do banco ou do terminal."""
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import Enum


class HotelError(Exception):
    """Erro esperado do sistema de reservas."""


class ValidationError(HotelError):
    pass


class ConflictError(HotelError):
    pass


class NotFoundError(HotelError):
    pass


class ReservationStatus(str, Enum):
    RESERVED = "reserved"
    CHECKED_IN = "checked_in"
    CHECKED_OUT = "checked_out"
    CANCELLED = "cancelled"


@dataclass(frozen=True)
class Stay:
    """A noite de chegada entra no cálculo; a data de saída não."""
    arrival: date
    departure: date

    def __post_init__(self) -> None:
        if any(not isinstance(value, date) or isinstance(value, datetime)
               for value in (self.arrival, self.departure)):
            raise ValidationError("Informe datas válidas, sem horários.")
        if self.departure <= self.arrival:
            raise ValidationError("A saída deve ser depois da chegada.")

    @property
    def nights(self) -> int:
        return (self.departure - self.arrival).days

    def overlaps(self, other: "Stay") -> bool:
        return self.arrival < other.departure and other.arrival < self.departure


@dataclass(frozen=True)
class Guest:
    id: int
    name: str
    email: str


@dataclass(frozen=True)
class Room:
    number: str
    category: str
    capacity: int
    nightly_cents: int


@dataclass(frozen=True)
class Reservation:
    id: int
    guest_id: int
    room_number: str
    stay: Stay
    party_size: int
    nightly_cents: int
    status: ReservationStatus

    @property
    def total(self) -> Decimal:
        return (Decimal(self.nightly_cents * self.stay.nights) / 100).quantize(
            Decimal("0.01")
        )

    def require_status(self, expected: ReservationStatus) -> None:
        if self.status != expected:
            raise ConflictError(f"Operação indisponível no estado: {self.status.value}.")
