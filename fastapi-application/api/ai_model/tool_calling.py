from collections.abc import Awaitable, Callable

from core.models.association_tables import OrderProduct
from core.models.db_helper import db_helper
from core.models.orders import Order
from core.models.products import Product
from sqlalchemy import Result, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload


async def fetch_products(
    session: AsyncSession,
) -> list[dict]:
    result = await session.execute(
        select(Product)
    )
    products = result.scalars().all()

    return [
        {
            "id": product.id,
            "title": product.title,
            "price": product.price,
            "description": product.description,
            "count": product.count,
        }
        for product in products
    ]

async def get_products() -> list[dict]:
    async with db_helper.session_factory() as session:
        return await fetch_products(session)


async def fetch_orders(
    session: AsyncSession,
    client_id: int
) -> list[dict]:
    stmt = select(Order).where(
        Order.client_id==client_id
    ).options(
        selectinload(Order.product_details).selectinload(OrderProduct.product)
    ).order_by(Order.id)
    result: Result = await session.execute(stmt)
    orders = result.scalars().all()
    return [
        {
            "id": order.id,
            "promocode": order.promocode,
            "product_details": [
                {
                    "product_id": detail.product_id,
                    "count": detail.count,
                    "product": {
                        "id": detail.product.id,
                        "title": detail.product.title,
                        "price": detail.product.price,
                        "count": detail.product.count
                    },
                }
                for detail in order.product_details
            ],
        }
        for order in orders
    ]


def get_orders_tool_for_user(
    client_id: int,
) -> Callable[[], Awaitable[list[dict]]]:
    async def get_orders() -> list[dict]:
        async with db_helper.session_factory() as session:
            return await fetch_orders(session, client_id=client_id)

    return get_orders

