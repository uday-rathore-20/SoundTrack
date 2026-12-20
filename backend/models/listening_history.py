from datetime import datetime, timezone

from sqlalchemy import Integer, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base


class ListeningHistory(Base):

    __tablename__ = "listening_history"

    # Unique Listening Record ID
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    # User ID
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    # Song ID
    song_id: Mapped[int] = mapped_column(
        ForeignKey("songs.id"),
        nullable=False
    )

    # Time when song was played
    played_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Duration listened in milliseconds
    duration_ms: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    # Relationship with User
    user = relationship(
        "User",
        back_populates="listening_history"
    )

    # Relationship with Song
    song = relationship(
        "Song"
    )