from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_session
from schemas.rooms_schema import RoomRead, RoomCreate, RoomUpdate
from dependencies import get_current_admin
from datetime import date
from services.rooms_service import (
    get_all_rooms,
    create_room,
    get_room_by_id,
    update_room,
    get_available_rooms,
)
from models.users import User

router = APIRouter(tags=["rooms"], prefix="/rooms")


@router.get("/available", response_model=list[RoomRead])
async def read_available_rooms(
    check_in: date,
    check_out: date,
    places: int,
    session: AsyncSession = Depends(get_session),
):
    return await get_available_rooms(check_in, check_out, places, session)


@router.get("", response_model=list[RoomRead])
async def read_rooms(session: AsyncSession = Depends(get_session)):
    return await get_all_rooms(session)


@router.get("/{room_id}", response_model=RoomRead)
async def read_room_by_id(room_id: int, session: AsyncSession = Depends(get_session)):
    return await get_room_by_id(room_id, session)


@router.post(
    "",
    status_code=201,
    response_model=RoomRead,
    dependencies=[Depends(get_current_admin)],
)
async def post_room(data: RoomCreate, session: AsyncSession = Depends(get_session)):
    return await create_room(data, session)


@router.patch(
    "/{room_id}", response_model=RoomRead, dependencies=[Depends(get_current_admin)]
)
async def change_room(
    room_id: int, data: RoomUpdate, session: AsyncSession = Depends(get_session)
):
    return await update_room(room_id, data, session)
