
from backend.database import SessionLocal
from backend.models.user import User
from backend.models.song import Song
from backend.models.artist import Artist
from backend.models.listening_history import ListeningHistory

db = SessionLocal()

try:
    # Find only our specifically labelled test records
    user = db.query(User).filter(
        User.username == "test_soundtrack_user",
        User.email == "test_soundtrack@example.com"
    ).first()

    song = db.query(Song).filter(
        Song.spotify_track_id == "test_track_001"
    ).first()

    artist = db.query(Artist).filter(
        Artist.spotify_artist_id == "test_artist_001"
    ).first()

    # Delete test listening history first
    if user and song:
        db.query(ListeningHistory).filter(
            ListeningHistory.user_id == user.id,
            ListeningHistory.song_id == song.id
        ).delete(synchronize_session=False)

    # Remove the test song-artist association
    if song and artist:
        song.artists.remove(artist)

    # Delete only the identified test records
    if song:
        db.delete(song)

    if artist:
        db.delete(artist)

    if user:
        db.delete(user)

    db.commit()

    print("Test data cleanup completed successfully!")

except Exception as error:
    db.rollback()
    print("Cleanup failed:", error)
    raise

finally:
    db.close()
