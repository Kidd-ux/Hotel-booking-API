import pytest
from datetime import date
from pydantic import ValidationError
from schemas.bookings_schema import BookingCreate


def test_valid_dates():
    booking = BookingCreate(
        room_id=1, check_in=date(2026, 12, 10), check_out=date(2026, 12, 12), places=1
    )
    assert booking.check_out == date(2026, 12, 12)


def test_same_day_dates():
    with pytest.raises(ValidationError):
        BookingCreate(
            room_id=1,
            check_in=date(2026, 12, 10),
            check_out=date(2026, 12, 10),
            places=1,
        )


def test_check_out_before_check_in():
    with pytest.raises(ValidationError):
        BookingCreate(
            room_id=1,
            check_in=date(2026, 12, 10),
            check_out=date(2026, 12, 9),
            places=1,
        )
