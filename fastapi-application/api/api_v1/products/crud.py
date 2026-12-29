from typing import Annotated

from core.models.db_helper import db_helper
from core.models.products import Image, Product
from fastapi import Depends
from sqlalchemy import Result, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from api.api_v1.products.schemas import (
    CreateImage,
    CreateProduct,
    ImageByID,
    ProductByID,
    UpdateImage,
    UpdatePartialProduct,
    UpdateProduct,
)

# ----------------------- Products --------------------------------

async def get_products(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
) -> list[ProductByID]:
    stmt = select(Product).options(selectinload(Product.images))
    result: Result = await session.execute(stmt)
    products = result.scalars().all()
    return products


async def create_product(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
    product: CreateProduct,
) -> CreateProduct:
    product_in = Product(**product.model_dump())

    session.add(product_in)

    await session.commit()
    await session.refresh(product_in)

    return product_in


async def put_product(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
    product: ProductByID,
    put_product: UpdateProduct,
) -> ProductByID:
    for key, value in put_product.model_dump().items():
        setattr(product, key, value)
    await session.commit()
    
    return product


async def patch_product(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
    product: ProductByID,
    patch_product: UpdatePartialProduct,
) -> ProductByID:
    for key, value in patch_product.model_dump(exclude_unset=True).items():
        setattr(product, key, value)
    await session.commit()
    
    return product


async def delete_product(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
    product: ProductByID
) -> str:
    await session.delete(product)
    await session.commit()
    return "The product successfully deleted"


# ----------------------- Images --------------------------------
async def get_images(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
) -> list[ImageByID]:
    stmt = select(Image).order_by(Image.id)
    result: Result = await session.execute(stmt)
    images = result.scalars().all()
    return images


async def create_image(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
    image: CreateImage,
) -> CreateImage:
    image_in = Image(**image.model_dump())

    session.add(image_in)

    await session.commit()
    await session.refresh(image_in)

    return image_in


async def put_image(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
    image: ImageByID,
    put_image: UpdateImage,
) -> ImageByID:
    for key, value in put_image.model_dump().items():
        setattr(image, key, value)
    await session.commit()
    
    return image


async def patch_image(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
    image: ImageByID,
    patch_image: UpdateImage,
) -> ImageByID:
    for key, value in patch_image.model_dump(exclude_unset=True).items():
        setattr(image, key, value)
    await session.commit()
    
    return image


async def delete_image(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
    image: ImageByID
) -> str:
    await session.delete(image)
    await session.commit()
    return "The image successfully deleted"

