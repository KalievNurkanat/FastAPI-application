from core.models.association_tables import OrderProduct
from core.models.orders import Order
from fastapi import HTTPException
from sqlalchemy import Result, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from api.api_v1.orders.dependencies import get_product_for_order
from api.api_v1.orders.schemas import (
    CreateOrder,
    OrderByID,
)


async def get_orders(
    session: AsyncSession,
    client_id: int
) -> list[OrderByID]:
    stmt = select(Order).where(
        Order.client_id==client_id
    ).options(
        selectinload(Order.product_details).selectinload(OrderProduct.product)
    ).order_by(Order.id)
    result: Result = await session.execute(stmt)
    orders = result.scalars().all()
    return orders


async def create_order(
    session: AsyncSession,
    order: CreateOrder,
    client_id: int,
) -> OrderByID:
    order_in = Order(
        promocode=order.promocode,
        created_at=order.created_at,
        client_id=client_id,
    )

    for item in order.product_details:
        if item.count <= 0:
            raise HTTPException(status_code=422, detail="Count must be positive")
        product = await get_product_for_order(session, item.product.id)
        if product.count < item.count:
            raise HTTPException(status_code=400, detail="Not enough products")
        product.count -= item.count
        order_in.product_details.append(
            OrderProduct(
                product=product,
                count=item.count
            )
        )
        
    session.add(order_in)
    await session.commit()

    stmt = (
        select(Order)
        .where(Order.id == order_in.id)
        .options(selectinload(Order.product_details).selectinload(OrderProduct.product))
    )
    result = await session.scalar(stmt)
    return result
    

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

