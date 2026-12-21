from types import SimpleNamespace

from backend.analytics.matching import get_matching_users


def make_user(user_id, username, artist_id, genre_id, song_id):
    artist = SimpleNamespace(id=artist_id, name=f"Artist {artist_id}")
    genre = SimpleNamespace(id=genre_id, name=f"Genre {genre_id}")

    song = SimpleNamespace(
        id=song_id,
        title=f"Song {song_id}",
        artists=[artist],
        genres=[genre],
    )

    history = [SimpleNamespace(song=song)]

    return SimpleNamespace(
        id=user_id,
        username=username,
        listening_history=history,
    )


def test_matching_users_ranking():
    current_user = make_user(1, "alpha", 10, 20, 30)
    similar_user = make_user(2, "beta", 10, 20, 30)
    different_user = make_user(3, "gamma", 99, 98, 97)

    empty_user = SimpleNamespace(
        id=4,
        username="empty",
        listening_history=[],
    )

    results = get_matching_users(
        current_user,
        [current_user, different_user, similar_user, empty_user],
    )

    assert len(results) == 3
    assert results[0]["username"] == "beta"
    assert results[0]["compatibility"] == 100.0
    assert results[0]["common_artists"] == ["Artist 10"]
    assert results[0]["common_genres"] == ["Genre 20"]
    assert results[0]["common_songs"] == ["Song 30"]

    assert results[1]["username"] == "gamma"
    assert results[1]["compatibility"] == 0.0

    assert results[2]["username"] == "empty"
    assert results[2]["compatibility"] is None


def test_matching_excludes_current_user_and_duplicates():
    current_user = make_user(1, "alpha", 10, 20, 30)
    other_user = make_user(2, "beta", 10, 20, 30)

    results = get_matching_users(
        current_user,
        [current_user, other_user, other_user],
    )

    assert len(results) == 1
    assert results[0]["user_id"] == 2