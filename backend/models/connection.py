from datetime import datetime, timezone

from sqlalchemy import Integer, ForeignKey, String, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base


class ConnectionRequest(Base):

    __tablename__ = "connection_requests"

    # Unique Request ID
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    # User who sends the request
    sender_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    # User who receives the request
    receiver_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    # Request Status
    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        nullable=False
    )

    # Request Creation Time
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Sender Relationship
    sender = relationship(
        "User",
        foreign_keys=[sender_id]
    )

    # Receiver Relationship
    receiver = relationship(
        "User",
        foreign_keys=[receiver_id]
    )