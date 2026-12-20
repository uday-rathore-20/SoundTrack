
from sqlalchemy import String, Integer, ForeignKey, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base
from backend.models.associations import song_genres


# Many-to-Many Association Table: Songs and Artists
song_artists = Table(
    "song_artists",
    Base.metadata,
    Column("song_id", ForeignKey("songs.id"), primary_key=True),
    Column("artist_id", ForeignKey("artists.id"), primary_key=True)
)


class Song(Base):
    __tablename__ = "songs"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    spotify_track_id: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )

    title: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    duration_ms: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    album_name: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )

    # Song-Artist relationship
    artists: Mapped[list["Artist"]] = relationship(
        "Artist",
        secondary=song_artists,
        back_populates="songs"
    )

    # Song-Genre relationship
    genres: Mapped[list["Genre"]] = relationship(
        "Genre",
        secondary=song_genres,
        back_populates="songs"
    )
