
from sqlalchemy import Table, Column, ForeignKey

from backend.database import Base


# Many-to-Many relationship between Songs and Genres
song_genres = Table(
    "song_genres",
    Base.metadata,

    Column(
        "song_id",
        ForeignKey("songs.id"),
        primary_key=True
    ),

    Column(
        "genre_id",
        ForeignKey("genres.id"),
        primary_key=True
    )
)
