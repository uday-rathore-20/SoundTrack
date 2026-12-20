from sqlalchemy import Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base


class UserPreference(Base):

    __tablename__ = "user_preferences"

    # Unique Preference ID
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

    # Preferred Artist ID
    preferred_artist_id: Mapped[int | None] = mapped_column(
        ForeignKey("artists.id"),
        nullable=True
    )

    # Preferred Genre ID
    preferred_genre_id: Mapped[int | None] = mapped_column(
        ForeignKey("genres.id"),
        nullable=True
    )

    # Relationship with User
    user = relationship("User")

    # Relationship with Artist
    artist = relationship("Artist")

    # Relationship with Genre
    genre = relationship("Genre")