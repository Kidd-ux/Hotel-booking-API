from fastapi import APIRouter, Depends
from dependencies import get_current_admin
from schemas.bookings_schema import BookingRead
from database import get_session
from sqlalchemy.ext.asyncio import AsyncSession
from services.bookings_service import admin_get_all_bookings, admin_cancel_booking
from fastapi import BackgroundTasks
from notifications import notify_booking_event

router = APIRouter(
    prefix="/admin", tags=["admin"], dependencies=[Depends(get_current_admin)]
)


@router.get("/bookings", response_model=list[BookingRead])
async def read_all_bookings(session: AsyncSession = Depends(get_session)):
    return await admin_get_all_bookings(session)


@router.post("/bookings/{booking_id}/cancel", response_model=BookingRead)
async def admin_cancel_bookings(
    booking_id: int,
    background_task: BackgroundTasks,
    session: AsyncSession = Depends(get_session),
):
    cancelled_booking = await admin_cancel_booking(booking_id, session)
    background_task.add_task(notify_booking_event, "cancelled", cancelled_booking.id)

    return cancelled_booking
