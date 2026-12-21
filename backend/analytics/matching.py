
import numpy as np


DEFAULT_WEIGHTS = {
    "artists": 0.50,
    "genres": 0.30,
    "songs": 0.20,
}


def jaccard_similarity(set_a, set_b):
    """Calculate Jaccard similarity between two sets."""
    a = set(set_a or [])
    b = set(set_b or [])

    union = a | b

    if not union:
        return None

    return len(a & b) / len(union)


def cosine_similarity(vector_a, vector_b):
    """Calculate cosine similarity using NumPy."""
    a = np.asarray(vector_a, dtype=float).flatten()
    b = np.asarray(vector_b, dtype=float).flatten()

    if a.shape != b.shape:
        raise ValueError("Vectors must have the same dimensions.")

    if a.size == 0:
        return None

    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)

    if norm_a == 0 or norm_b == 0:
        return None

    return float(np.dot(a, b) / (norm_a * norm_b))


def calculate_compatibility(user_a_sets, user_b_sets, weights=None):
    """Calculate weighted music compatibility."""
    weights = weights or DEFAULT_WEIGHTS

    if any(value < 0 for value in weights.values()):
        raise ValueError("Weights cannot be negative.")

    total_weight = sum(weights.values())

    if total_weight <= 0:
        raise ValueError("At least one weight must be positive.")

    similarities = {}
    weighted_total = 0
    used_weight = 0

    for category in ("artists", "genres", "songs"):
        a = user_a_sets.get(category, set())
        b = user_b_sets.get(category, set())

        if not a or not b:
            continue

        score = jaccard_similarity(a, b)
        weight = weights.get(category, 0)

        similarities[category] = score
        weighted_total += score * weight
        used_weight += weight

    if used_weight == 0:
        return {
            "compatibility": None,
            "similarities": similarities,
            "data_available": False,
        }

    return {
        "compatibility": round(
            weighted_total / used_weight * 100, 2
        ),
        "similarities": similarities,
        "data_available": True,
    }


def _get_user_sets(user, preferences=None):
    """Get artist, genre and song IDs from listening history."""
    artists = set()
    genres = set()
    songs = set()

    for record in getattr(user, "listening_history", []) or []:
        song = getattr(record, "song", None)

        if song is None:
            continue

        if song.id is not None:
            songs.add(song.id)

        for artist in getattr(song, "artists", []) or []:
            if artist.id is not None:
                artists.add(artist.id)

        for genre in getattr(song, "genres", []) or []:
            if genre.id is not None:
                genres.add(genre.id)

    for preference in preferences or []:
        artist_id = getattr(preference, "preferred_artist_id", None)
        genre_id = getattr(preference, "preferred_genre_id", None)

        if artist_id is not None:
            artists.add(artist_id)

        if genre_id is not None:
            genres.add(genre_id)

    return {
        "artists": artists,
        "genres": genres,
        "songs": songs,
    }


def _common_names(user_a, user_b, category, common_ids):
    """Get readable names of common music preferences."""
    names = {}

    for user in (user_a, user_b):
        for record in getattr(user, "listening_history", []) or []:
            song = getattr(record, "song", None)

            if song is None:
                continue

            if category == "songs":
                if song.id in common_ids:
                    names[song.id] = song.title

            elif category == "artists":
                for artist in getattr(song, "artists", []) or []:
                    if artist.id in common_ids:
                        names[artist.id] = artist.name

            elif category == "genres":
                for genre in getattr(song, "genres", []) or []:
                    if genre.id in common_ids:
                        names[genre.id] = genre.name

    return sorted(set(names.values()))


def get_matching_users(current_user, users, preferences=None, weights=None):
    """Find and rank users by music compatibility."""
    preferences = preferences or {}

    current_sets = _get_user_sets(
        current_user,
        preferences.get(current_user.id, []),
    )

    results = []
    seen_ids = set()

    for user in users:
        if user.id == current_user.id or user.id in seen_ids:
            continue

        seen_ids.add(user.id)

        other_sets = _get_user_sets(
            user,
            preferences.get(user.id, []),
        )

        score = calculate_compatibility(
            current_sets,
            other_sets,
            weights,
        )

        common_ids = {
            category: current_sets[category] & other_sets[category]
            for category in ("artists", "genres", "songs")
        }

        results.append({
            "user_id": user.id,
            "username": user.username,
            "compatibility": score["compatibility"],
            "data_available": score["data_available"],
            "similarities": score["similarities"],
            "common_artists": _common_names(
                current_user, user, "artists", common_ids["artists"]
            ),
            "common_genres": _common_names(
                current_user, user, "genres", common_ids["genres"]
            ),
            "common_songs": _common_names(
                current_user, user, "songs", common_ids["songs"]
            ),
        })

    results.sort(
        key=lambda item: (
            item["compatibility"] is not None,
            item["compatibility"] if item["compatibility"] is not None else -1,
            item["username"].lower(),
            item["user_id"],
        ),
        reverse=True,
    )

    return results
