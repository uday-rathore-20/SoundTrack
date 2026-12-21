
from datetime import datetime, timezone

from sqlalchemy import String, Integer, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base


class User(Base):

    __tablename__ = "users"

    # Unique user ID
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    # Username
    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    # Email
    email: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    # Hashed password (never plaintext)
    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    # Full name
    full_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    # Profile picture
    profile_picture: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    # User bio
    bio: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )
    # Account creation date
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationship with Connected Accounts
    connected_accounts: Mapped[list["ConnectedAccount"]] = relationship(
        "ConnectedAccount",
        back_populates="user"
    )

    # Relationship with Listening History
    listening_history: Mapped[list["ListeningHistory"]] = relationship(
        "ListeningHistory",
        back_populates="user"
    )
