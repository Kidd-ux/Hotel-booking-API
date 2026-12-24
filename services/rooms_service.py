from schemas.rooms_schema import RoomCreate
from sqlalchemy.ext.asyncio import AsyncSession
from models.rooms import Room
from models.bookings import Booking
from sqlalchemy import select, asc, or_, and_
from exceptions import (
    RoomAlreadyExistsError,
    RoomNotFoundError,
    InvalidBookingDatesError,
)
from datetime import date, timezone, datetime


async def get_all_rooms(session: AsyncSession):
    query = select(Room).order_by(asc(Room.id))

    res = await session.execute(query)

    rooms = res.scalars().all()

    return rooms


async def get_room_by_id(room_id: int, session: AsyncSession):
    room = await session.get(Room, room_id)
    if room is None:
        raise RoomNotFoundError()
    return room


async def create_room(data: RoomCreate, session: AsyncSession):
    exists_room = (
        await session.execute(select(Room).where(Room.number == data.number))
    ).scalar_one_or_none()

    if exists_room is not None:
        raise RoomAlreadyExistsError()

    room = Room(
        number=data.number, capacity=data.capacity, price_per_night=data.price_per_night
    )
    session.add(room)
    await session.commit()

    return room


async def update_room(room_id: int, data, session: AsyncSession):
    room = await session.get(Room, room_id)

    if room is None:
        raise RoomNotFoundError

    if data.number is not None:
        room.number = data.number
    if data.capacity is not None:
        room.capacity = data.capacity
    if data.price_per_night is not None:
        room.price_per_night = data.price_per_night
    if data.is_active is not None:
        room.is_active = data.is_active

    await session.commit()

    return room


async def get_available_rooms(
    check_in: date, check_out: date, places: int, session: AsyncSession
):
    if check_in >= check_out:
        raise InvalidBookingDatesError()

    now = datetime.now(timezone.utc)

    query = select(Booking.room_id).where(
        Booking.check_out > check_in,
        check_out > Booking.check_in,
        or_(
            Booking.status == "confirmed",
            and_(Booking.status == "pending", Booking.expires_at > now),
        ),
    )

    busy_ids = (await session.execute(query)).scalars().all()

    query_2 = (
        select(Room)
        .where(
            Room.is_active == True, Room.capacity >= places, Room.id.not_in(busy_ids)
        )
        .order_by(Room.number)
    )

    available_rooms = (await session.execute(query_2)).scalars().all()

    return available_rooms
