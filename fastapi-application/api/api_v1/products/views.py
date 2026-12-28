from typing import Annotated

from core.models.db_helper import db_helper
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from api.api_v1.products import crud
from api.api_v1.products.dependencies import get_image_by_id, get_product_by_id
from api.api_v1.products.schemas import (
    BaseImage,
    CreateImage,
    CreateProduct,
    ImageByID,
    ProductByID,
    UpdateImage,
    UpdatePartialProduct,
    UpdateProduct,
)

router = APIRouter(
    tags=["Product"]
)


@router.get("/", response_model=list[ProductByID])
async def get_products(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
) -> list[ProductByID]:
    return await crud.get_products(
        session
    )


@router.post("/create", response_model=CreateProduct)
async def create_product(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
    product: CreateProduct
) -> CreateProduct:
    return await crud.create_product(
        session, 
        product
    )


@router.put("/update", response_model=UpdateProduct)
async def put_product(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
    product: Annotated[ProductByID, Depends(get_product_by_id)],
    put_product: UpdateProduct,
) -> ProductByID:
    return await crud.put_product(
        session, 
        product,
        put_product
    )


@router.patch("/partial-update", response_model=UpdatePartialProduct)
async def patch_product(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
    product: Annotated[ProductByID, Depends(get_product_by_id)],
    patch_product: UpdatePartialProduct,
) -> ProductByID:
    return await crud.patch_product(
        session,
        product,
        patch_product
    )


@router.delete("/delete", status_code=404)
async def delete_product(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
    product: Annotated[ProductByID, Depends(get_product_by_id)],
) -> str:
    return await crud.delete_product(
        session,
        product
    )


@router.get("/images", response_model=list[ImageByID])
async def get_images(
session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
) -> list[ImageByID]:
    return await crud.get_images(
        session
    )


@router.post("/create-image", response_model=CreateImage)
async def create_image(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
    image: CreateImage
) -> CreateImage:
    return await crud.create_image(
        session, 
        image
    )


@router.put("/update-image", response_model=UpdateProduct)
async def put_image(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
    image: Annotated[ImageByID, Depends(get_image_by_id)],
    put_image: UpdateImage,
) -> ImageByID:
    return await crud.put_image(
        session, 
        image,
        put_image
    )
    

@router.patch("/partial-update-image", response_model=UpdateImage)
async def patch_Image(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
    image: Annotated[ImageByID, Depends(get_image_by_id)],
    patch_image: UpdateImage,
) -> ImageByID:
    return await crud.patch_image(
        session,
        image,
        patch_image
    )


@router.delete("/delete-image", status_code=404)
async def delete_image(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
    image: Annotated[ImageByID, Depends(get_product_by_id)],
) -> str:
    return await crud.delete_image(
        session,
        image
    )


