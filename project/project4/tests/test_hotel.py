import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier

from hotel.models import ConflictError, NotFoundError, ReservationStatus, Stay, ValidationError
from hotel.repository import SQLiteRepository
from hotel.service import HotelService


class HotelTest(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "hotel.sqlite3"
        self.repository = SQLiteRepository(self.path)
        self.repository.initialize()
        self.today = date(2030, 6, 1)
        self.hotel = HotelService(self.repository, today=lambda: self.today)
        self.stay = Stay(self.today, self.today + timedelta(days=2))
        self.guest = self.hotel.register_guest("Pessoa Exemplo", "aluno@example.com")
        self.hotel.register_room("A101", "Duplo", 2, "149,90")

    def reserve(self):
        return self.hotel.reserve(self.guest.id, "A101", self.stay, 2)

    def test_invalid_date_range(self):
        with self.assertRaises(ValidationError):
            Stay(self.today, self.today)

    def test_same_day_turnover_is_not_an_overlap(self):
        next_stay = Stay(self.stay.departure, self.stay.departure + timedelta(days=1))
        self.assertFalse(self.stay.overlaps(next_stay))
        self.reserve()
        self.assertEqual(self.hotel.reserve(self.guest.id, "A101", next_stay, 1).room_number, "A101")

    def test_total_is_exact_and_room_id_is_normalized(self):
        booking = self.hotel.reserve(self.guest.id, "a101", self.stay, 1)
        self.assertEqual(booking.room_number, "A101")
        self.assertEqual(booking.total, Decimal("299.80"))

    def test_refuses_overlapping_reservation(self):
        self.reserve()
        conflicting = Stay(self.today + timedelta(days=1), self.today + timedelta(days=3))
        with self.assertRaises(ConflictError):
            self.hotel.reserve(self.guest.id, "A101", conflicting, 1)
        self.assertEqual(len(self.hotel.list_reservations()), 1)

    def test_availability_filters_by_capacity_and_calendar(self):
        self.hotel.register_room("A102", "Família", 4, "200.15")
        self.hotel.register_room("A103", "Individual", 1, "100.00")
        self.reserve()
        self.assertEqual([r.number for r in self.hotel.availability(self.stay, 2)], ["A102"])

    def test_rejects_more_people_than_room_capacity(self):
        with self.assertRaises(ValidationError):
            self.hotel.reserve(self.guest.id, "A101", self.stay, 3)

    def test_rejects_stay_in_the_past(self):
        self.today += timedelta(days=1)
        with self.assertRaises(ValidationError):
            self.reserve()

    def test_cancel_frees_room_and_preserves_history(self):
        reservation = self.reserve()
        self.hotel.cancel(reservation.id)
        other = self.reserve()
        self.assertNotEqual(reservation.id, other.id)
        self.assertEqual(self.hotel.get_reservation(reservation.id).status, ReservationStatus.CANCELLED)
        self.assertEqual(self.hotel.list_reservations(ReservationStatus.CANCELLED)[0].id, reservation.id)

    def test_reschedule_rechecks_availability_and_updates_total(self):
        reservation = self.reserve()
        altered = Stay(self.today + timedelta(days=1), self.today + timedelta(days=4))
        updated = self.hotel.reschedule(reservation.id, altered)
        self.assertEqual(updated.total, Decimal("449.70"))
        self.assertEqual(self.hotel.get_reservation(reservation.id).stay, altered)

    def test_failed_reschedule_keeps_original_stay(self):
        first = self.reserve()
        another = Stay(self.stay.departure, self.stay.departure + timedelta(days=2))
        self.hotel.reserve(self.guest.id, "A101", another, 1)
        with self.assertRaises(ConflictError):
            self.hotel.reschedule(first.id, another)
        self.assertEqual(self.hotel.get_reservation(first.id).stay, self.stay)

    def test_check_in_then_check_out(self):
        booking = self.reserve()
        self.assertEqual(self.hotel.check_in(booking.id).status, ReservationStatus.CHECKED_IN)
        with self.assertRaises(ConflictError):
            self.hotel.cancel(booking.id)
        with self.assertRaises(ConflictError):
            self.hotel.check_out(booking.id)
        self.today = self.stay.departure
        self.assertEqual(self.hotel.check_out(booking.id).status, ReservationStatus.CHECKED_OUT)

    def test_check_in_before_arrival_is_refused(self):
        booking = self.reserve()
        self.today -= timedelta(days=1)
        with self.assertRaises(ConflictError):
            self.hotel.check_in(booking.id)

    def test_unchecked_checkout_is_refused(self):
        booking = self.reserve()
        self.today = self.stay.departure
        with self.assertRaises(ConflictError):
            self.hotel.check_out(booking.id)

    def test_next_guest_cannot_check_in_while_room_is_occupied(self):
        current = self.reserve()
        self.hotel.check_in(current.id)
        next_stay = Stay(self.stay.departure, self.stay.departure + timedelta(days=1))
        next_booking = self.hotel.reserve(self.guest.id, "A101", next_stay, 1)
        self.today = next_stay.arrival
        with self.assertRaises(ConflictError):
            self.hotel.check_in(next_booking.id)
        self.hotel.check_out(current.id)
        self.assertEqual(self.hotel.check_in(next_booking.id).status, ReservationStatus.CHECKED_IN)

    def test_reopens_saved_database(self):
        booking = self.reserve()
        hotel = HotelService(SQLiteRepository(self.path))
        self.assertEqual(hotel.get_reservation(booking.id), booking)

    def test_duplicate_email_is_refused_even_in_uppercase(self):
        with self.assertRaises(ConflictError):
            self.hotel.register_guest("Outro", "ALUNO@EXAMPLE.COM")

    def test_duplicate_room_is_refused(self):
        with self.assertRaises(ConflictError):
            self.hotel.register_room("a101", "Outro", 2, "2.50")

    def test_invalid_nightly_prices_are_refused(self):
        for price in ("NaN", "Infinity", "0", "-1", "2.001", "not a price"):
            with self.subTest(price=price), self.assertRaises(ValidationError):
                self.hotel.register_room("A102", "Outro", 1, price)

    def test_unknown_guest_and_room_are_refused(self):
        with self.assertRaises(NotFoundError):
            self.hotel.reserve(999, "A101", self.stay, 1)
        with self.assertRaises(NotFoundError):
            self.hotel.reserve(self.guest.id, "999", self.stay, 1)

    def test_concurrent_reservations_create_only_one_booking(self):
        both_ready = Barrier(2)

        def book():
            both_ready.wait(timeout=5)
            try:
                self.reserve()
                return "reserved"
            except ConflictError:
                return "conflict"

        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(lambda _: book(), range(2)))
        self.assertCountEqual(results, ["reserved", "conflict"])
        self.assertEqual(len(self.hotel.list_reservations()), 1)


if __name__ == "__main__":
    unittest.main()
