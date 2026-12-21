
from backend.crud import (
    get_user_by_id,
    get_user_listening_history,
)

from backend.analytics.statistics import (
    get_listening_summary,
    get_top_artists,
    get_top_songs,
    get_top_genres,
)


def generate_music_profile(db, user_id, limit=5):
    """
    Generate a reusable music taste profile for a user.

    Requires:
        db: SQLAlchemy database session
        user_id: Existing user ID
        limit: Number of favourite items to return
    """

    if limit < 1:
        raise ValueError("Limit must be at least 1.")

    user = get_user_by_id(db, user_id)

    if user is None:
        return None

    history = get_user_listening_history(db, user_id)

    summary = get_listening_summary(history)

    favourite_artists = get_top_artists(history, limit)
    favourite_songs = get_top_songs(history, limit)
    favourite_genres = get_top_genres(history, limit)

    artist_total = sum(
        item["play_count"] for item in favourite_artists
    )

    genre_total = sum(
        item["play_count"] for item in favourite_genres
    )

    song_total = sum(
        item["play_count"] for item in favourite_songs
    )

    total = artist_total + genre_total + song_total

    if total:
        distribution = {
            "artists": round(artist_total / total * 100, 2),
            "genres": round(genre_total / total * 100, 2),
            "songs": round(song_total / total * 100, 2),
        }
    else:
        distribution = {
            "artists": 0,
            "genres": 0,
            "songs": 0,
        }

    return {
        "user_id": user.id,
        "username": user.username,

        "favourite_artists": favourite_artists,
        "favourite_genres": favourite_genres,
        "favourite_songs": favourite_songs,

        "listening_preferences": {
            "total_plays": summary["total_listening_records"],
            "total_minutes": summary["total_duration_minutes"],
            "total_hours": summary["total_duration_hours"],
        },

        "music_preference_distribution": distribution,

        "data_available": len(history) > 0,
    }
