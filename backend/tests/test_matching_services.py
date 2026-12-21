"""Service-level regression tests for matching and music taste profiles."""
from types import SimpleNamespace as NS

import pytest

from backend.analytics import matching, profiles, service


def artist(identifier, name=None):
    return NS(id=identifier, name=name or f"artist-{identifier}")


def genre(identifier, name=None):
    return NS(id=identifier, name=name or f"genre-{identifier}")


def song(identifier, artists=(), genres=(), title=None):
    return NS(
        id=identifier,
        title=title or f"song-{identifier}",
        artists=list(artists),
        genres=list(genres),
    )


def user(identifier, username, songs=()):
    return NS(
        id=identifier,
        username=username,
        listening_history=[
            NS(song=item, duration_ms=180000) for item in songs
        ],
    )


class FakeQuery:
    def __init__(self, records):
        self.records = records

    def filter(self, *_args, **_kwargs):
        return self

    def all(self):
        return self.records


class FakeDB:
    def __init__(self, preferences=()):
        self.preferences = list(preferences)

    def query(self, _model):
        return FakeQuery(self.preferences)


def install_matching_db(monkeypatch, users, preferences=()):
    by_id = {item.id: item for item in users}
    monkeypatch.setattr(
        service, "get_user_by_id", lambda _db, uid: by_id.get(uid)
    )
    monkeypatch.setattr(service, "get_all_users", lambda _db: users)
    return FakeDB(preferences)


def test_identical_preferences_produce_100_percent_and_shared_names(monkeypatch):
    a = user(1, "alpha", [song(10, [artist(1, "Muse")], [genre(2, "Rock")])])
    b = user(2, "beta", [song(10, [artist(1, "Muse")], [genre(2, "Rock")])])
    db = install_matching_db(monkeypatch, [a, b])

    result = service.get_matching_recommendations(db, 1)

    assert len(result) == 1
    assert result[0]["compatibility"] == 100.0
    assert result[0]["common_artists"] == ["Muse"]
    assert result[0]["common_genres"] == ["Rock"]
    assert result[0]["common_songs"] == ["song-10"]


def test_completely_different_preferences_score_zero(monkeypatch):
    a = user(1, "alpha", [song(10, [artist(1)], [genre(1)])])
    b = user(2, "beta", [song(20, [artist(2)], [genre(2)])])
    db = install_matching_db(monkeypatch, [a, b])

    result = service.get_matching_recommendations(db, 1)

    assert result[0]["compatibility"] == 0.0
    assert result[0]["data_available"] is True
    assert result[0]["common_artists"] == []


def test_partial_similarity_uses_weighted_jaccard_score(monkeypatch):
    a = user(1, "alpha", [
        song(1, [artist(1)], [genre(1)]),
        song(2, [artist(2)], [genre(2)]),
    ])
    b = user(2, "beta", [
        song(1, [artist(1)], [genre(3)]),
        song(3, [artist(3)], [genre(2)]),
    ])
    db = install_matching_db(monkeypatch, [a, b])

    result = service.get_matching_recommendations(db, 1)[0]

    assert result["compatibility"] == 33.33
    assert result["similarities"] == {
        "artists": pytest.approx(1 / 3),
        "genres": pytest.approx(1 / 3),
        "songs": pytest.approx(1 / 3),
    }


def test_empty_history_is_marked_insufficient_and_ranked_after_valid_match(monkeypatch):
    a = user(1, "alpha", [song(1, [artist(1)], [genre(1)])])
    no_data = user(2, "empty")
    match = user(3, "match", [song(1, [artist(1)], [genre(1)])])
    db = install_matching_db(monkeypatch, [a, no_data, match])

    results = service.get_matching_recommendations(db, 1)

    assert [item["user_id"] for item in results] == [3, 2]
    assert results[0]["compatibility"] == 100.0
    assert results[0]["insufficient_data"] is False
    assert results[1]["compatibility"] is None
    assert results[1]["insufficient_data"] is True


def test_current_user_is_excluded_even_if_present_in_users(monkeypatch):
    a = user(1, "alpha", [song(1, [artist(1)])])
    b = user(2, "beta", [song(1, [artist(1)])])
    db = install_matching_db(monkeypatch, [a, b])

    results = service.get_matching_recommendations(db, 1)

    assert [item["user_id"] for item in results] == [2]


def test_ranking_orders_highest_compatibility_first(monkeypatch):
    a = user(1, "alpha", [
        song(1, [artist(1)], [genre(1)]),
        song(2, [artist(2)], [genre(2)]),
    ])
    perfect = user(2, "perfect", [
        song(1, [artist(1)], [genre(1)]),
        song(2, [artist(2)], [genre(2)]),
    ])
    partial = user(3, "partial", [
        song(1, [artist(1)], [genre(3)]),
        song(3, [artist(3)], [genre(2)]),
    ])
    none = user(4, "none", [song(9, [artist(9)], [genre(9)])])
    db = install_matching_db(monkeypatch, [a, partial, none, perfect])

    results = service.get_matching_recommendations(db, 1)

    assert [item["user_id"] for item in results] == [2, 3, 4]
    assert [item["compatibility"] for item in results] == [100.0, 33.33, 0.0]


def test_equal_scores_use_case_insensitive_username_tiebreaker(monkeypatch):
    a = user(1, "alpha", [song(1, [artist(1)])])
    zed = user(2, "Zed", [song(2, [artist(2)])])
    beta = user(3, "beta", [song(3, [artist(3)])])
    db = install_matching_db(monkeypatch, [a, zed, beta])

    results = service.get_matching_recommendations(db, 1)

    assert [item["username"] for item in results] == ["beta", "Zed"]


def test_unknown_user_returns_none(monkeypatch):
    monkeypatch.setattr(service, "get_user_by_id", lambda *_args: None)
    assert service.get_matching_recommendations(FakeDB(), 999) is None


def test_empty_preferences_and_empty_histories_return_no_score():
    result = matching.calculate_compatibility({}, {})
    assert result == {
        "compatibility": None,
        "similarities": {},
        "data_available": False,
    }


def test_jaccard_identical_disjoint_and_empty_boundaries():
    assert matching.jaccard_similarity({1, 2}, {1, 2}) == 1.0
    assert matching.jaccard_similarity({1, 2}, {3, 4}) == 0.0
    assert matching.jaccard_similarity(set(), set()) is None


def test_cosine_similarity_normal_and_zero_vector_cases():
    assert matching.cosine_similarity([1, 0], [1, 0]) == pytest.approx(1.0)
    assert matching.cosine_similarity([1, 0], [0, 1]) == pytest.approx(0.0)
    assert matching.cosine_similarity([0, 0], [1, 1]) is None
    assert matching.cosine_similarity([0, 0], [0, 0]) is None
    assert matching.cosine_similarity([], []) is None


def test_cosine_similarity_rejects_dimension_mismatch():
    with pytest.raises(ValueError, match="same dimensions"):
        matching.cosine_similarity([1, 2], [1])


def test_cosine_similarity_returns_none_for_non_finite_values():
    assert matching.cosine_similarity(
        [float("nan"), 1], [1, 1]
    ) is None


def test_compatibility_score_boundaries_and_weight_renormalization():
    identical = {"artists": {1}, "genres": {1}, "songs": {1}}
    disjoint = {"artists": {2}, "genres": {2}, "songs": {2}}
    assert matching.calculate_compatibility(
        identical, identical
    )["compatibility"] == 100.0
    assert matching.calculate_compatibility(
        identical, disjoint
    )["compatibility"] == 0.0

    # Only artist data is present for both users; its configured weight is
    # renormalized to 100%.
    partial_a = {"artists": {1}, "genres": set(), "songs": set()}
    partial_b = {"artists": {1}, "genres": set(), "songs": set()}
    assert matching.calculate_compatibility(
        partial_a, partial_b
    )["compatibility"] == 100.0


def test_compatibility_rejects_invalid_weights():
    with pytest.raises(ValueError, match="Unknown weight"):
        matching.calculate_compatibility({}, {}, {"mood": 1.0})
    with pytest.raises(ValueError, match="non-negative"):
        matching.calculate_compatibility({}, {}, {"artists": -1.0})
    with pytest.raises(ValueError, match="At least one"):
        matching.calculate_compatibility({}, {}, {"artists": 0.0})


def test_saved_preferences_contribute_to_match_without_history(monkeypatch):
    a = user(1, "alpha")
    b = user(2, "beta")
    pref_a = NS(
        user_id=1, preferred_artist_id=42, preferred_genre_id=None,
        artist=artist(42, "Boards of Canada"), genre=None,
    )
    pref_b = NS(
        user_id=2, preferred_artist_id=42, preferred_genre_id=None,
        artist=artist(42, "Boards of Canada"), genre=None,
    )
    db = install_matching_db(monkeypatch, [a, b], [pref_a, pref_b])

    result = service.get_matching_recommendations(db, 1)[0]

    assert result["compatibility"] == 100.0
    assert result["common_artists"] == ["Boards of Canada"]


def test_music_profile_aggregates_top_items_and_listening_totals(monkeypatch):
    profile_user = NS(id=1, username="alpha")
    history = [NS(duration_ms=60000), NS(duration_ms=120000)]
    monkeypatch.setattr(profiles, "get_user_by_id", lambda *_args: profile_user)
    monkeypatch.setattr(
        profiles, "get_user_listening_history", lambda *_args: history
    )
    monkeypatch.setattr(
        profiles, "get_listening_summary",
        lambda _h: {
            "total_listening_records": 2,
            "total_duration_minutes": 3.0,
            "total_duration_hours": 0.05,
        },
    )
    monkeypatch.setattr(
        profiles, "get_top_artists",
        lambda *_args: [{"artist_id": 1, "name": "Muse", "play_count": 2}],
    )
    monkeypatch.setattr(
        profiles, "get_top_genres",
        lambda *_args: [{"genre_id": 1, "name": "Rock", "play_count": 1}],
    )
    monkeypatch.setattr(
        profiles, "get_top_songs",
        lambda *_args: [{"song_id": 1, "title": "Song", "play_count": 1}],
    )

    result = profiles.generate_music_profile(None, 1)

    assert result["listening_preferences"] == {
        "total_plays": 2, "total_minutes": 3.0, "total_hours": 0.05
    }
    assert result["music_preference_distribution"] == {
        "artists": 50.0, "genres": 25.0, "songs": 25.0
    }
    assert result["data_available"] is True


def test_music_profile_empty_history_returns_zero_distribution(monkeypatch):
    profile_user = NS(id=1, username="alpha")
    monkeypatch.setattr(profiles, "get_user_by_id", lambda *_args: profile_user)
    monkeypatch.setattr(profiles, "get_user_listening_history", lambda *_args: [])
    monkeypatch.setattr(
        profiles, "get_listening_summary",
        lambda _h: {
            "total_listening_records": 0,
            "total_duration_minutes": 0,
            "total_duration_hours": 0,
        },
    )
    monkeypatch.setattr(profiles, "get_top_artists", lambda *_args: [])
    monkeypatch.setattr(profiles, "get_top_genres", lambda *_args: [])
    monkeypatch.setattr(profiles, "get_top_songs", lambda *_args: [])

    result = profiles.generate_music_profile(None, 1)

    assert result["data_available"] is False
    assert result["music_preference_distribution"] == {
        "artists": 0, "genres": 0, "songs": 0
    }


def test_music_profile_unknown_user_and_invalid_limit(monkeypatch):
    monkeypatch.setattr(profiles, "get_user_by_id", lambda *_args: None)
    assert profiles.generate_music_profile(None, 999) is None
    with pytest.raises(ValueError, match="at least 1"):
        profiles.generate_music_profile(None, 1, limit=0)
