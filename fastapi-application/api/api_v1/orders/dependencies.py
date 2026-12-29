from core.models.orders import Order
from core.models.products import Product
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


async def get_product_for_order(
    session: AsyncSession,
    product_id: int
):
    stmt = (
        select(Product)
        .where(Product.id == product_id)
        .with_for_update()
    )

    result = await session.execute(stmt)
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return product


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
    