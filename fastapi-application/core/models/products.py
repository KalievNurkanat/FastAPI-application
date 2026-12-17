from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.models import Base

if TYPE_CHECKING:
    from core.models.association_tables import OrderProduct
    from core.models.categories import Category
    from core.models.orders import Order


class Product(Base):
    title: Mapped[str] = mapped_column(
        String(255)
    )
    price: Mapped[float]
    description: Mapped[str] = mapped_column(
        String(255)
    )
    count: Mapped[int]
    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id"),
        nullable=True,
        default=None
    )
    register_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=datetime.now(timezone.utc)
    )
    category: Mapped["Category"] = relationship(
        back_populates="products",
        overlaps="products, category"
    )
    images: Mapped[list["Image"]] = relationship(
        back_populates="product",
        overlaps="images, product"
    )
    orders: Mapped[list["Order"]] = relationship(
        secondary="order_product_association",
        back_populates="products",
        overlaps="product_details"
    )
    order_details: Mapped[list["OrderProduct"]] = relationship(
        back_populates="product",
        overlaps="orders, products"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    __table_args__ = (
        CheckConstraint(
            "price > 0", 
            name="price"
        ),
        CheckConstraint(
            "count <= 10000 and count >= 0",
            name="count"
        )
    )


class Image(Base):
    image_path: Mapped[str]
    product_id: Mapped[int | None] = mapped_column(
        ForeignKey("products.id"),
        default=None
    )
    product: Mapped["Product"] = relationship(
        back_populates="images",
        overlaps="images, product"
    )
