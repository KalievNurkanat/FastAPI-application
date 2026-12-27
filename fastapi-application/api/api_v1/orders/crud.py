from core.models.association_tables import OrderProduct
from core.models.orders import Order
from core.models.users import User
from sqlalchemy import Result, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from api.api_v1.orders.schemas import (
    CreateOrder,
    UpdateOrder,
)
from api.api_v1.orders.schemas import (
    Order as sch_order,
)
from api.api_v1.products.dependencies import get_product_by_id


async def get_orders(
    session: AsyncSession,
    client_id: int
) -> list[sch_order]:
    stmt = select(Order).where(
        Order.client_id==client_id
    ).order_by(
        Order.id
    )
    result: Result = await session.execute(stmt)
    orders = result.scalars().all()
    return orders

from fastapi import HTTPException


async def create_order(
    session: AsyncSession,
    order: CreateOrder,
    client_id: int,
) -> Order:
    details = []
    for item in order.product_details:
        product = await get_product_by_id(session, item.product.id)
        if item.count <= 0:
            raise HTTPException(status_code=422, detail="Count must be positive")
        if product.count < item.count:
            raise HTTPException(status_code=400, detail="Not enough products")
        product.count -= item.count
        details.append(OrderProduct(product=product, count=item.count))

    order_in = Order(
        promocode=order.promocode,
        created_at=order.created_at,
        client_id=client_id,
        product_details=details,
    )
    session.add(order_in)
    await session.commit()

    stmt = (
        select(Order)
        .where(Order.id == order_in.id)
        .options(selectinload(Order.product_details).selectinload(OrderProduct.product))
    )
    return await session.scalar(stmt)
    

# async def put_order(
#         session: AsyncSession,
#         order: sch_order,
#         put_order: UpdateOrder,
# ) -> sch_order:
#     for key, value in put_order.model_dump().items():
#         setattr(order, key, value)
#     await session.commit()
    
#     return order


# async def patch_order(
#         session: AsyncSession,
#         order: sch_order,
#         patch_order: UpdateOrder,
# ) -> sch_order:
#     for key, value in patch_order.model_dump(exclude_unset=True).items():
#         setattr(order, key, value)
#     await session.commit()
    
#     return order


# async def delete_order(
#         session: AsyncSession,
#         order: sch_order
# ) -> str:
#     session.delete(order)
#     session.commit()
#     return "The order successfully deleted"

