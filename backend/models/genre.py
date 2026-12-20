
from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base
from backend.models.associations import song_genres


class Genre(Base):
    __tablename__ = "genres"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    name: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )

    # Genre-Song relationship
    songs: Mapped[list["Song"]] = relationship(
        "Song",
        secondary=song_genres,
        back_populates="genres"
    )
