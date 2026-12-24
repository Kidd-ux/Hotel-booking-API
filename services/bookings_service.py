from models.rooms import Room
from models.users import User
from models.bookings import Booking
from exceptions import (
    RoomNotFoundError,
    RoomNotAvailableError,
    TooManyGuestsError,
    InvalidBookingDatesError,
    BookingConflictError,
    BookingNotFoundError,
    BookingNotPayableError,
    BookingAlreadyCancelledError,
)
from datetime import timedelta, datetime, date, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from schemas.bookings_schema import BookingCreate
from sqlalchemy import select, or_, and_


async def create_booking(
    data: BookingCreate, current_user: User, session: AsyncSession
):
    query_get_room = select(Room).where(Room.id == data.room_id).with_for_update()
    room = (await session.execute(query_get_room)).scalar_one_or_none()

    if room is None:
        raise RoomNotFoundError()

    if not room.is_active:
        raise RoomNotAvailableError()

    if data.places > room.capacity:
        raise TooManyGuestsError()

    today = date.today()

    now = datetime.now(timezone.utc)

    limit = today + timedelta(days=30)

    if data.check_in < today or data.check_in > limit:
        raise InvalidBookingDatesError()

    date_of_expired = now + timedelta(minutes=15)

    conflict_booking_query = select(Booking).where(
        Booking.room_id == data.room_id,
        Booking.check_out > data.check_in,
        data.check_out > Booking.check_in,
        or_(
            Booking.status == "confirmed",
            and_(Booking.status == "pending", Booking.expires_at > now),
        ),
    )

    conflict = (await session.execute(conflict_booking_query)).scalars().first()

    if conflict is not None:
        raise BookingConflictError()

    room_price = (data.check_out - data.check_in).days * room.price_per_night

    booking = Booking(
        room_id=data.room_id,
        owner_id=current_user.id,
        check_in=data.check_in,
        check_out=data.check_out,
        places=data.places,
        price=room_price,
        expires_at=date_of_expired,
    )

    session.add(booking)
    await session.commit()

    return booking


async def pay_booking(booking_id: int, current_user: User, session: AsyncSession):
    booking = await session.get(Booking, booking_id)

    if booking is None:
        raise BookingNotFoundError()

    user_id = current_user.id

    if booking.owner_id != user_id:
        raise BookingNotFoundError()

    now = datetime.now(timezone.utc)

    if booking.status != "pending" or booking.expires_at <= now:
        raise BookingNotPayableError()

    booking.expires_at = None
    booking.status = "confirmed"

    await session.commit()

    return booking


async def get_user_bookings(current_user: User, session: AsyncSession):
    user_id = current_user.id

    query = select(Booking).where(Booking.owner_id == user_id).order_by(Booking.id)

    bookings = (await session.execute(query)).scalars().all()

    return bookings


async def cancel_booking(booking_id: int, current_user: User, session: AsyncSession):
    user_id = current_user.id

    booking = await session.get(Booking, booking_id)

    if booking is None:
        raise BookingNotFoundError()

    if booking.owner_id != user_id:
        raise BookingNotFoundError()

    if booking.status == "cancelled":
        raise BookingAlreadyCancelledError()

    booking.status = "cancelled"
    booking.expires_at = None

    await session.commit()

    return booking


async def admin_get_all_bookings(session: AsyncSession):
    query = select(Booking).order_by(Booking.check_in)

    bookings = (await session.execute(query)).scalars().all()

    return bookings


async def admin_cancel_booking(booking_id: int, session: AsyncSession):
    booking = await session.get(Booking, booking_id)

    if booking is None:
        raise BookingNotFoundError()

    if booking.status == "cancelled":
        raise BookingAlreadyCancelledError()

    booking.status = "cancelled"
    booking.expires_at = None

    await session.commit()

    return booking
