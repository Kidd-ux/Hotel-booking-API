from fastapi import APIRouter, Depends
from schemas.users_schema import UserRead, UserCreate, UserLogin, Token
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_session
from services.users_service import reg_user, login_user
from dependencies import get_current_user, get_current_admin

router = APIRouter(tags=["users"])


@router.post("/register", response_model=UserRead, status_code=201)
async def user_register(data: UserCreate, session: AsyncSession = Depends(get_session)):
    return await reg_user(data, session)


@router.post("/login", response_model=Token)
async def login_router(data: UserLogin, session: AsyncSession = Depends(get_session)):
    token = await login_user(data, session)
    return Token(access_token=token, token_type="bearer")


@router.get("/me", response_model=UserRead)
async def get_me(user=Depends(get_current_user)):
    return user
