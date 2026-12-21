
from collections import Counter


def get_listening_summary(history):
    """Calculate total listening records and duration."""
    records = list(history or [])

    total_duration_ms = sum(
        max(0, getattr(record, "duration_ms", 0) or 0)
        for record in records
    )

    return {
        "total_listening_records": len(records),
        "total_duration_ms": total_duration_ms,
        "total_duration_minutes": round(total_duration_ms / 60000, 2),
        "total_duration_hours": round(total_duration_ms / 3600000, 2),
    }


def get_top_songs(history, limit=5):
    counts = Counter()

    for record in history or []:
        song = getattr(record, "song", None)

        if song:
            counts[(song.id, song.title)] += 1

    return [
        {
            "song_id": song_id,
            "title": title,
            "play_count": count
        }
        for (song_id, title), count in counts.most_common(limit)
    ]


def get_top_artists(history, limit=5):
    counts = Counter()

    for record in history or []:
        song = getattr(record, "song", None)

        if song:
            artists = {
                artist.id: artist
                for artist in (getattr(song, "artists", []) or [])
            }

            for artist in artists.values():
                counts[(artist.id, artist.name)] += 1

    return [
        {
            "artist_id": artist_id,
            "name": name,
            "play_count": count
        }
        for (artist_id, name), count in counts.most_common(limit)
    ]


def get_top_genres(history, limit=5):
    counts = Counter()

    for record in history or []:
        song = getattr(record, "song", None)

        if song:
            genres = {
                genre.id: genre
                for genre in (getattr(song, "genres", []) or [])
            }

            for genre in genres.values():
                counts[(genre.id, genre.name)] += 1

    return [
        {
            "genre_id": genre_id,
            "name": name,
            "play_count": count
        }
        for (genre_id, name), count in counts.most_common(limit)
    ]
