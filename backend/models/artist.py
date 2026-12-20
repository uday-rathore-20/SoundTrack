from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base
from backend.models.song import song_artists


class Artist(Base):

    __tablename__ = "artists"

    # Unique Artist ID
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    # Spotify Artist ID
    spotify_artist_id: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    # Artist Name
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    # Relationship with Songs
    songs: Mapped[list["Song"]] = relationship(
        "Song",
        secondary=song_artists,
        back_populates="artists"
    )