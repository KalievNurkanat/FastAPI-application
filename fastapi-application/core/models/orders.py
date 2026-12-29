from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.models import Base

if TYPE_CHECKING:
    from core.models.association_tables import OrderProduct
    from core.models.products import Product
    from core.models.users import User


class Order(Base):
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
    promocode: Mapped[str | None]
    client_id: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )
    client: Mapped["User"] = relationship(
        back_populates="orders",
        overlaps="client, orders"
    )
    products: Mapped[list["Product"]] = relationship(
        secondary="order_product_association",
        back_populates="orders",
        overlaps="order_details"
    )
    product_details: Mapped[list["OrderProduct"]] = relationship(
        back_populates="order",
        overlaps="orders, products"
    )


