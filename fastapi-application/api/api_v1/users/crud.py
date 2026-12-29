from auth.auth_utils import hash_password
from core.models import User
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.engine import Result
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from api.api_v1.users.schemas import CreateUser, ReadUser, ReadUserOrders


async def get_users(
    session: AsyncSession,
) -> list[ReadUser]:
    stmt = select(User).order_by(User.id)
    result: Result = await session.execute(stmt)
    users = result.scalars().all()
    return users


async def get_user_orders(
    session: AsyncSession,
    user_id: int
) -> list[ReadUserOrders]:
    stmt = (
        select(User)
        .where(User.id == user_id)
        .options(selectinload(User.orders))
    )
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return user

    
async def create_user(
    session: AsyncSession,
    user_params: CreateUser,
) -> CreateUser:
    password = hash_password(
        password=user_params.password
    )
    user = User(username=user_params.username,
                password=password, 
                email=user_params.email, 
                is_active=user_params.is_active
            )
    session.add(user)
    await session.commit()
    await session.refresh(user)

    return user