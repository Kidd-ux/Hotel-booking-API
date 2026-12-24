from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_session
from dependencies import get_current_user
from schemas.bookings_schema import BookingCreate, BookingRead
from services.bookings_service import (
    create_booking,
    pay_booking,
    get_user_bookings,
    cancel_booking,
)
from models.users import User
from notifications import notify_booking_event

router = APIRouter(tags=["bookings"], prefix="/bookings")


@router.post("", response_model=BookingRead, status_code=201)
async def post_bookings(
    background_tasks: BackgroundTasks,
    data: BookingCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    booking = await create_booking(data, current_user, session)
    background_tasks.add_task(notify_booking_event, "created", booking.id)

    return booking


@router.post("/{booking_id}/pay", response_model=BookingRead)
async def booking_pay(
    background_tasks: BackgroundTasks,
    booking_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    paid_booking = await pay_booking(booking_id, current_user, session)
    background_tasks.add_task(notify_booking_event, "paid", paid_booking.id)

    return paid_booking


@router.get("", response_model=list[BookingRead])
async def read_user_booking(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await get_user_bookings(current_user, session)


@router.post("/{booking_id}/cancel", response_model=BookingRead)
async def post_cancel(
    background_tasks: BackgroundTasks,
    booking_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    cancelled_booking = await cancel_booking(booking_id, current_user, session)
    background_tasks.add_task(notify_booking_event, "cancelled", cancelled_booking.id)

    return cancelled_booking
