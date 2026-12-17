from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from core.models.base import Base


class Message(Base):
    conversation_id: Mapped[int]
    role: Mapped[str]
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )
    message: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        default=lambda: datetime.now(timezone.utc)
    )
    
    