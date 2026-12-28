from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class BaseOrder(BaseModel):
    promocode: str | None = None
    created_at: datetime | None
    

class OrderByID(BaseOrder):
    id: int
    product_details: list[SetProductForOrder]


class ReadOrder(BaseOrder):
    pass


class CreateOrder(BaseOrder):
    product_details: list[SetProductForOrder]
    

class ProductByID(BaseModel):
    id: int


class SetProductForOrder(BaseModel):
    count: int = Field(gt=0)
    product: ProductByID


class UpdateOrder(CreateOrder):
    pass


class DeleteOrder(BaseOrder):
    pass