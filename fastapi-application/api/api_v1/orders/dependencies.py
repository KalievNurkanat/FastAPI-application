from core.models.orders import Order
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession


async def get_order_by_id(
    session: AsyncSession,
    order_id: int
):
    order = await session.get(Order, order_id)
    if order is None:
        raise HTTPException(
            status_code=404,
            detail="The order not found"
        )
    return order
    