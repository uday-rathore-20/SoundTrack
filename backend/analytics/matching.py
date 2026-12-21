
import numpy as np


DEFAULT_WEIGHTS = {
    "artists": 0.50,
    "genres": 0.30,
    "songs": 0.20,
}


def jaccard_similarity(set_a, set_b):
    """Calculate similarity between two sets."""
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

    if not np.all(np.isfinite(a)) or not np.all(np.isfinite(b)):
        return None

    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)

    if norm_a == 0 or norm_b == 0:
        return None

    score = float(np.dot(a, b) / (norm_a * norm_b))

    return max(-1.0, min(1.0, score))


def calculate_compatibility(user_a_sets, user_b_sets, weights=None):
    """Calculate weighted music compatibility from 0 to 100."""
    weights = DEFAULT_WEIGHTS if weights is None else weights

    for category, value in weights.items():
        if category not in DEFAULT_WEIGHTS:
            raise ValueError(f"Unknown weight category: {category}")

        if not np.isfinite(value) or value < 0:
            raise ValueError("Weights must be finite and non-negative.")

    total_weight = sum(weights.get(category, 0) for category in DEFAULT_WEIGHTS)

    if total_weight <= 0:
        raise ValueError("At least one weight must be positive.")

    similarities = {}
    weighted_total = 0.0
    used_weight = 0.0

    for category in ("artists", "genres", "songs"):
        a = set(user_a_sets.get(category, set()) or [])
        b = set(user_b_sets.get(category, set()) or [])

        if not a or not b:
            continue

        score = jaccard_similarity(a, b)
        weight = weights.get(category, 0)

        similarities[category] = score

        if weight > 0:
            weighted_total += score * weight
            used_weight += weight

    if used_weight == 0:
        return {
            "compatibility": None,
            "similarities": similarities,
            "data_available": False,
        }

    compatibility = (weighted_total / used_weight) * 100

    return {
        "compatibility": round(max(0, min(100, compatibility)), 2),
        "similarities": similarities,
        "data_available": True,
    }


def _get_user_sets(user, preferences=None):
    """Collect unique artist, genre and song IDs."""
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


def _common_names(user_a, user_b, category, common_ids, preferences=None):
    """Find readable names from history and saved preferences."""
    names = {}

    for user in (user_a, user_b):
        for record in getattr(user, "listening_history", []) or []:
            song = getattr(record, "song", None)

            if song is None:
                continue

            if category == "songs" and song.id in common_ids:
                names[song.id] = song.title

            elif category == "artists":
                for artist in getattr(song, "artists", []) or []:
                    if artist.id in common_ids:
                        names[artist.id] = artist.name

            elif category == "genres":
                for genre in getattr(song, "genres", []) or []:
                    if genre.id in common_ids:
                        names[genre.id] = genre.name

    if category in ("artists", "genres"):
        preferences = preferences or {}

        for user in (user_a, user_b):
            for preference in preferences.get(user.id, []) or []:
                if category == "artists":
                    item = getattr(preference, "artist", None)
                    item_id = getattr(preference, "preferred_artist_id", None)
                else:
                    item = getattr(preference, "genre", None)
                    item_id = getattr(preference, "preferred_genre_id", None)

                if item_id in common_ids and item is not None:
                    names[item_id] = item.name

    return sorted(set(names.values()), key=str.lower)


def _build_match_reason(common_artists, common_genres, common_songs, data_available):
    """Create a short explanation for a recommendation."""
    if not data_available:
        return (
            "Not enough shared music data to calculate a reliable "
            "compatibility score."
        )

    parts = []

    if common_artists:
        parts.append("artists: " + ", ".join(common_artists[:3]))

    if common_genres:
        parts.append("genres: " + ", ".join(common_genres[:3]))

    if common_songs:
        parts.append("songs: " + ", ".join(common_songs[:3]))

    if not parts:
        return "Your music profiles have measurable similarity."

    return "You have shared music interests in " + "; ".join(parts) + "."


def get_matching_users(current_user, users, preferences=None, weights=None):
    """Find and rank users by music compatibility."""
    preferences = preferences or {}

    current_sets = _get_user_sets(
        current_user,
        preferences.get(current_user.id, []),
    )

    results = []
    seen_ids = {current_user.id}

    for user in users:
        if user.id in seen_ids:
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

        common_artists = _common_names(
            current_user, user, "artists",
            common_ids["artists"], preferences
        )

        common_genres = _common_names(
            current_user, user, "genres",
            common_ids["genres"], preferences
        )

        common_songs = _common_names(
            current_user, user, "songs",
            common_ids["songs"], preferences
        )

        results.append({
            "user_id": user.id,
            "username": user.username,
            "compatibility": score["compatibility"],
            "data_available": score["data_available"],
            "insufficient_data": not score["data_available"],
            "similarities": score["similarities"],
            "common_artists": common_artists,
            "common_genres": common_genres,
            "common_songs": common_songs,
            "match_reason": _build_match_reason(
                common_artists,
                common_genres,
                common_songs,
                score["data_available"],
            ),
        })

    results.sort(
        key=lambda item: (
            item["compatibility"] is None,
            -(item["compatibility"] or 0),
            item["username"].lower(),
            item["user_id"],
        )
    )

    return results
