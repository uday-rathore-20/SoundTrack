import backend.models

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from backend.database import SessionLocal
from backend.models.song import Song
from backend.models.genre import Genre


def test_song_genre_relationship():

    with SessionLocal() as db:

        # 1. Create or retrieve a test genre
        genre = db.scalar(
            select(Genre).where(
                Genre.name == "SoundTrack Test Genre"
            )
        )

        if genre is None:
            genre = Genre(name="SoundTrack Test Genre")
            db.add(genre)
            db.flush()

        # 2. Create or retrieve a test song
        song = db.scalar(
            select(Song).where(
                Song.spotify_track_id == "soundtrack-test-track-001"
            )
        )

        if song is None:
            song = Song(
                spotify_track_id="soundtrack-test-track-001",
                title="SoundTrack Test Song",
                duration_ms=210000,
                album_name="Test Album"
            )
            db.add(song)
            db.flush()

        # 3. Establish the relationship
        if genre not in song.genres:
            song.genres.append(genre)

        db.commit()

        song_id = song.id
        genre_id = genre.id

    # 4. Verify after opening a fresh session
    with SessionLocal() as db:

        song = db.scalar(
            select(Song)
            .options(selectinload(Song.genres))
            .where(Song.id == song_id)
        )

        genre = db.scalar(
            select(Genre)
            .options(selectinload(Genre.songs))
            .where(Genre.id == genre_id)
        )

        assert genre in song.genres
        assert song in genre.songs

        print("\nSong-Genre Relationship Test PASSED!")
        print("Song:", song.title)
        print("Genre:", genre.name)
        print("Song genres:", [g.name for g in song.genres])
        print("Genre songs:", [s.title for s in genre.songs])


if __name__ == "__main__":
    test_song_genre_relationship()