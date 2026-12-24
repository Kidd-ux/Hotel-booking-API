from schemas.users_schema import UserCreate, UserLogin
from sqlalchemy import select
from models.users import User
from exceptions import EmailAlreadyExistsError, InvalidCredentialsError
from security import hash_password, create_access_token, verify_password
from sqlalchemy.ext.asyncio import AsyncSession


async def reg_user(data: UserCreate, session: AsyncSession):
    query = select(User).where(User.email == data.email)
    existing_user = (await session.execute(query)).scalar_one_or_none()
    if existing_user is not None:
        raise EmailAlreadyExistsError()

    user = User(email=data.email, hashed_password=hash_password(data.password))
    session.add(user)
    await session.commit()

    return user


async def login_user(data: UserLogin, session: AsyncSession):
    query = select(User).where(User.email == data.email)
    user = (await session.execute(query)).scalar_one_or_none()

    if user is None:
        raise InvalidCredentialsError()

    if verify_password(data.password, user.hashed_password):
        return create_access_token(user.id)
    else:
        raise InvalidCredentialsError()
