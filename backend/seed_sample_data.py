
from datetime import datetime, timezone, timedelta

from backend.database import SessionLocal
from backend.models.user import User
from backend.models.song import Song
from backend.models.artist import Artist
from backend.models.genre import Genre
from backend.models.listening_history import ListeningHistory


def seed_sample_data():
    db = SessionLocal()

    try:
        print("\n--- SOUNDTRACK SAMPLE DATA ---")

        # 1. CREATE DEMO USERS
        users_data = [
            {
                "username": "demo_user_01",
                "email": "demo01@soundtrack.test",
                "password_hash": "DEMO_ONLY_NOT_A_REAL_PASSWORD_HASH",
                "full_name": "Aarav Sharma"
            },
            {
                "username": "demo_user_02",
                "email": "demo02@soundtrack.test",
                "password_hash": "DEMO_ONLY_NOT_A_REAL_PASSWORD_HASH",
                "full_name": "Riya Verma"
            }
        ]

        users = []

        for data in users_data:
            user = db.query(User).filter(
                User.username == data["username"]
            ).first()

            if not user:
                user = User(**data)
                db.add(user)
                db.flush()

            users.append(user)

        print("Demo users ready:", len(users))

        # 2. CREATE DEMO ARTISTS
        artists_data = [
            ("demo_artist_01", "The Midnight Echoes"),
            ("demo_artist_02", "Aarohi Waves"),
            ("demo_artist_03", "Neon Skyline")
        ]

        artists = {}

        for spotify_id, name in artists_data:
            artist = db.query(Artist).filter(
                Artist.spotify_artist_id == spotify_id
            ).first()

            if not artist:
                artist = Artist(
                    spotify_artist_id=spotify_id,
                    name=name
                )
                db.add(artist)
                db.flush()

            artists[spotify_id] = artist

        print("Demo artists ready:", len(artists))

        # 3. CREATE DEMO SONGS
        songs_data = [
            {
                "spotify_track_id": "demo_track_01",
                "title": "City Lights",
                "duration_ms": 210000,
                "album_name": "Midnight Stories",
                "artist_ids": ["demo_artist_01"]
            },
            {
                "spotify_track_id": "demo_track_02",
                "title": "Ocean Dreams",
                "duration_ms": 195000,
                "album_name": "Blue Horizon",
                "artist_ids": ["demo_artist_02"]
            },
            {
                "spotify_track_id": "demo_track_03",
                "title": "Neon Nights",
                "duration_ms": 225000,
                "album_name": "After Dark",
                "artist_ids": ["demo_artist_03", "demo_artist_01"]
            },
            {
                "spotify_track_id": "demo_track_04",
                "title": "Golden Skies",
                "duration_ms": 240000,
                "album_name": "New Beginnings",
                "artist_ids": ["demo_artist_02"]
            }
        ]

        songs = {}

        for data in songs_data:
            song = db.query(Song).filter(
                Song.spotify_track_id == data["spotify_track_id"]
            ).first()

            if not song:
                song = Song(
                    spotify_track_id=data["spotify_track_id"],
                    title=data["title"],
                    duration_ms=data["duration_ms"],
                    album_name=data["album_name"]
                )
                db.add(song)
                db.flush()

            for artist_id in data["artist_ids"]:
                artist = artists[artist_id]

                if artist not in song.artists:
                    song.artists.append(artist)

            songs[data["spotify_track_id"]] = song

        print("Demo songs ready:", len(songs))

        # 4. CREATE DEMO GENRES
        genres_data = ["Pop", "Indie", "Electronic", "Ambient"]

        for genre_name in genres_data:
            genre = db.query(Genre).filter(
                Genre.name == genre_name
            ).first()

            if not genre:
                db.add(Genre(name=genre_name))

        print("Demo genres ready:", len(genres_data))

        # 5. CREATE DEMO LISTENING HISTORY
        history_data = [
            ("demo_track_01", 0, 210000, 1),
            ("demo_track_02", 0, 180000, 2),
            ("demo_track_03", 0, 225000, 3),
            ("demo_track_02", 1, 195000, 1),
            ("demo_track_04", 1, 240000, 2),
            ("demo_track_01", 1, 200000, 3)
        ]

        for track_id, user_index, duration, days_ago in history_data:
            user = users[user_index]
            song = songs[track_id]

            played_at = datetime.now(timezone.utc) - timedelta(
                days=days_ago
            )

            existing = db.query(ListeningHistory).filter(
                ListeningHistory.user_id == user.id,
                ListeningHistory.song_id == song.id,
                ListeningHistory.played_at == played_at
            ).first()

            # Use a fixed demo timestamp so rerunning this script
            # does not create duplicate listening records.
            if not existing:
                db.add(
                    ListeningHistory(
                        user_id=user.id,
                        song_id=song.id,
                        duration_ms=duration,
                        played_at=played_at
                    )
                )

        db.commit()

        print("\nSUCCESS: Sample data inserted!")
        print("Demo users:", len(users))
        print("Demo artists:", len(artists))
        print("Demo songs:", len(songs))
        print("Demo genres:", len(genres_data))

    except Exception as error:
        db.rollback()
        print("\nSample data insertion failed:", error)
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_sample_data()
