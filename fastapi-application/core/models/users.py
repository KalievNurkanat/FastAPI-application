from typing import TYPE_CHECKING

from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.models import Base

if TYPE_CHECKING:
    from core.models.orders import Order


class User(Base):
    username: Mapped[str] = mapped_column(
        nullable=False, 
        unique=True
    )
    password: Mapped[str] = mapped_column(
        nullable=False
    )
    email: Mapped[str] = mapped_column(
        unique=True
    )
    orders: Mapped[list["Order"]] = relationship(
        back_populates="client",
        overlaps="orders, client"
    )
    is_active: Mapped[bool] = mapped_column(
        default=True
    )
    
