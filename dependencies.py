import jwt
from config import settings
from models.users import User
from exceptions import InvalidAuthTokenError, PermissionDeniedError
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Depends
from database import get_session
from sqlalchemy.ext.asyncio import AsyncSession

bearer = HTTPBearer()


async def get_current_user(
    header: HTTPAuthorizationCredentials = Depends(bearer),
    session: AsyncSession = Depends(get_session),
) -> User:
    token = header.credentials
    try:
        payload = jwt.decode(
            jwt=token, key=settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
    except jwt.InvalidTokenError:
        raise InvalidAuthTokenError()
    try:
        user_id = int(payload["sub"])
    except (ValueError, KeyError, TypeError):
        raise InvalidAuthTokenError()

    user = await session.get(User, user_id)
    if user is None:
        raise InvalidAuthTokenError()

    return user


async def get_current_admin(user: User = Depends(get_current_user)):
    if user.role != "admin":
        raise PermissionDeniedError()

    return user
