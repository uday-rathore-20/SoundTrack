
from datetime import datetime

from sqlalchemy.orm import Session

from backend.models.user import User
from backend.models.song import Song
from backend.models.artist import Artist
from backend.models.listening_history import ListeningHistory


# =====================================================
# USER CRUD OPERATIONS
# =====================================================

def create_user(
    db: Session,
    username: str,
    email: str,
    password_hash: str,
    full_name: str,
    bio: str | None = None
):
    if db.query(User).filter(
        (User.username == username) | (User.email == email)
    ).first():
        raise ValueError("Username or email already exists")

    new_user = User(
        username=username,
        email=email,
        password_hash=password_hash,
        full_name=full_name,
        bio=bio
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user
    except Exception:
        db.rollback()
        raise


def get_user_by_id(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()


def get_all_users(db: Session):
    return db.query(User).all()


def update_user(db: Session, user_id: int, update_data: dict):
    user = get_user_by_id(db, user_id)

    if user is None:
        return None

    allowed_fields = {"username", "email", "full_name", "bio"}

    for field, value in update_data.items():
        if field in allowed_fields:
            setattr(user, field, value)

    try:
        db.commit()
        db.refresh(user)
        return user
    except Exception:
        db.rollback()
        raise


def delete_user(db: Session, user_id: int):
    user = get_user_by_id(db, user_id)

    if user is None:
        return False

    try:
        db.delete(user)
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise


# =====================================================
# SONG CRUD OPERATIONS
# =====================================================

def create_song(
    db: Session,
    spotify_track_id: str,
    title: str,
    duration_ms: int,
    album_name: str | None = None
):
    existing_song = db.query(Song).filter(
        Song.spotify_track_id == spotify_track_id
    ).first()

    if existing_song:
        return existing_song

    new_song = Song(
        spotify_track_id=spotify_track_id,
        title=title,
        duration_ms=duration_ms,
        album_name=album_name
    )

    try:
        db.add(new_song)
        db.commit()
        db.refresh(new_song)
        return new_song
    except Exception:
        db.rollback()
        raise


def get_song_by_id(db: Session, song_id: int):
    return db.query(Song).filter(Song.id == song_id).first()


def get_song_by_spotify_id(db: Session, spotify_track_id: str):
    return db.query(Song).filter(
        Song.spotify_track_id == spotify_track_id
    ).first()


def get_all_songs(db: Session):
    return db.query(Song).all()


def update_song(db: Session, song_id: int, update_data: dict):
    song = get_song_by_id(db, song_id)

    if song is None:
        return None

    allowed_fields = {"title", "duration_ms", "album_name"}

    for field, value in update_data.items():
        if field in allowed_fields:
            setattr(song, field, value)

    try:
        db.commit()
        db.refresh(song)
        return song
    except Exception:
        db.rollback()
        raise


def delete_song(db: Session, song_id: int):
    song = get_song_by_id(db, song_id)

    if song is None:
        return False

    try:
        db.delete(song)
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise


# =====================================================
# ARTIST CRUD OPERATIONS
# =====================================================

def create_artist(
    db: Session,
    spotify_artist_id: str,
    name: str
):
    existing_artist = db.query(Artist).filter(
        Artist.spotify_artist_id == spotify_artist_id
    ).first()

    if existing_artist:
        return existing_artist

    new_artist = Artist(
        spotify_artist_id=spotify_artist_id,
        name=name
    )

    try:
        db.add(new_artist)
        db.commit()
        db.refresh(new_artist)
        return new_artist
    except Exception:
        db.rollback()
        raise


def get_artist_by_id(db: Session, artist_id: int):
    return db.query(Artist).filter(Artist.id == artist_id).first()


def get_artist_by_spotify_id(db: Session, spotify_artist_id: str):
    return db.query(Artist).filter(
        Artist.spotify_artist_id == spotify_artist_id
    ).first()


def get_all_artists(db: Session):
    return db.query(Artist).all()


def update_artist(db: Session, artist_id: int, update_data: dict):
    artist = get_artist_by_id(db, artist_id)

    if artist is None:
        return None

    allowed_fields = {"name"}

    for field, value in update_data.items():
        if field in allowed_fields:
            setattr(artist, field, value)

    try:
        db.commit()
        db.refresh(artist)
        return artist
    except Exception:
        db.rollback()
        raise


def delete_artist(db: Session, artist_id: int):
    artist = get_artist_by_id(db, artist_id)

    if artist is None:
        return False

    try:
        db.delete(artist)
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise


# =====================================================
# LISTENING HISTORY CRUD OPERATIONS
# =====================================================

def create_listening_history(
    db: Session,
    user_id: int,
    song_id: int,
    duration_ms: int,
    played_at: datetime | None = None
):
    if get_user_by_id(db, user_id) is None:
        raise ValueError("User does not exist")

    if get_song_by_id(db, song_id) is None:
        raise ValueError("Song does not exist")

    history_data = {
        "user_id": user_id,
        "song_id": song_id,
        "duration_ms": duration_ms
    }

    if played_at is not None:
        history_data["played_at"] = played_at

    new_history = ListeningHistory(**history_data)

    try:
        db.add(new_history)
        db.commit()
        db.refresh(new_history)
        return new_history
    except Exception:
        db.rollback()
        raise


def get_listening_history_by_id(db: Session, history_id: int):
    return db.query(ListeningHistory).filter(
        ListeningHistory.id == history_id
    ).first()


def get_user_listening_history(db: Session, user_id: int):
    return db.query(ListeningHistory).filter(
        ListeningHistory.user_id == user_id
    ).order_by(ListeningHistory.played_at.desc()).all()


def get_all_listening_history(db: Session):
    return db.query(ListeningHistory).all()


def update_listening_history(
    db: Session,
    history_id: int,
    update_data: dict
):
    history = get_listening_history_by_id(db, history_id)

    if history is None:
        return None

    allowed_fields = {"duration_ms", "played_at"}

    for field, value in update_data.items():
        if field in allowed_fields:
            setattr(history, field, value)

    try:
        db.commit()
        db.refresh(history)
        return history
    except Exception:
        db.rollback()
        raise


def delete_listening_history(db: Session, history_id: int):
    history = get_listening_history_by_id(db, history_id)

    if history is None:
        return False

    try:
        db.delete(history)
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise
