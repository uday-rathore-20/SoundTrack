import uuid
from backend.database import SessionLocal
from backend import crud


def test_crud_operations():
    db = SessionLocal()

    try:
        test_id = uuid.uuid4().hex[:8]
        print("\n--- SOUNDTRACK CRUD TESTING ---")

        # 1. CREATE USER
        user = crud.create_user(
            db=db,
                       username=f"test_soundtrack_user_{test_id}",
            email=f"test_soundtrack_{test_id}@example.com",
            password_hash="test_hashed_password",
            full_name="SoundTrack Test User"
        )
        print("User created:", user.username)

        # 2. CREATE SONG
        song = crud.create_song(
            db=db,
            spotify_track_id=f"test_track_{test_id}",
            title="Test Music Track",
            duration_ms=210000,
            album_name="Test Album"
        )
        print("Song created:", song.title)

        # 3. CREATE ARTIST
        artist = crud.create_artist(
            db=db,
            spotify_artist_id=f"test_artist_{test_id}",
            name="Test Music Artist"
        )
        print("Artist created:", artist.name)

        # 4. CONNECT ARTIST WITH SONG
        song.artists.append(artist)
        db.commit()
        db.refresh(song)

        print("Artist connected to song:",
              [a.name for a in song.artists])

        # 5. CREATE LISTENING HISTORY
        history = crud.create_listening_history(
            db=db,
            user_id=user.id,
            song_id=song.id,
            duration_ms=210000
        )
        print("Listening history created:", history.id)

        # 6. READ USER
        found_user = crud.get_user_by_id(db, user.id)
        print("User read:", found_user.username)

        # 7. READ SONG
        found_song = crud.get_song_by_id(db, song.id)
        print("Song read:", found_song.title)

        # 8. READ ARTIST
        found_artist = crud.get_artist_by_id(db, artist.id)
        print("Artist read:", found_artist.name)

        # 9. READ LISTENING HISTORY
        user_history = crud.get_user_listening_history(db, user.id)
        print("User listening records:", len(user_history))

        # 10. UPDATE USER
        updated_user = crud.update_user(
            db,
            user.id,
            {"full_name": "Updated SoundTrack User"}
        )
        print("Updated user:", updated_user.full_name)

        # 11. UPDATE SONG
        updated_song = crud.update_song(
            db,
            song.id,
            {"title": "Updated Test Track"}
        )
        print("Updated song:", updated_song.title)

        # 12. UPDATE ARTIST
        updated_artist = crud.update_artist(
            db,
            artist.id,
            {"name": "Updated Test Artist"}
        )
        print("Updated artist:", updated_artist.name)

        # 13. UPDATE LISTENING HISTORY
        updated_history = crud.update_listening_history(
            db,
            history.id,
            {"duration_ms": 180000}
        )
        print("Updated listening duration:",
              updated_history.duration_ms)

        print("\nSUCCESS: CRUD operations tested!")

    except Exception as error:
        db.rollback()
        print("\nTEST FAILED:", error)
        raise

    finally:
        db.close()


if __name__ == "__main__":
    test_crud_operations()
