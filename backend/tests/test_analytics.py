
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from backend.analytics import (
    jaccard_similarity,
    cosine_similarity,
    calculate_compatibility,
    get_listening_summary,
    get_top_songs,
    get_top_artists,
    get_top_genres,
    get_daily_activity,
    get_weekly_activity,
    get_monthly_activity,
)


def make_history():
    artist = SimpleNamespace(id=1, name="Artist A")
    genre = SimpleNamespace(id=1, name="Pop")

    song1 = SimpleNamespace(
        id=1,
        title="Song A",
        artists=[artist],
        genres=[genre],
    )

    song2 = SimpleNamespace(
        id=2,
        title="Song B",
        artists=[artist],
        genres=[genre],
    )

    return [
        SimpleNamespace(
            song=song1,
            duration_ms=180000,
            played_at=datetime(2026, 12, 20, tzinfo=timezone.utc),
        ),
        SimpleNamespace(
            song=song2,
            duration_ms=200000,
            played_at=datetime(2026, 12, 21, tzinfo=timezone.utc),
        ),
    ]


def test_jaccard_similarity():
    assert jaccard_similarity({1, 2, 3}, {2, 3, 4}) == pytest.approx(0.5)


def test_jaccard_empty_sets():
    assert jaccard_similarity(set(), set()) is None
    assert jaccard_similarity(set(), {1}) == 0


def test_cosine_similarity():
    assert cosine_similarity([1, 0], [1, 0]) == pytest.approx(1.0)
    assert cosine_similarity([1, 0], [0, 1]) == pytest.approx(0.0)


def test_cosine_zero_vector():
    assert cosine_similarity([0, 0], [1, 2]) is None


def test_cosine_different_dimensions():
    with pytest.raises(ValueError):
        cosine_similarity([1, 2], [1, 2, 3])


def test_weighted_compatibility():
    user_a = {
        "artists": {1, 2},
        "genres": {1, 2},
        "songs": {1, 2},
    }

    user_b = {
        "artists": {1, 2},
        "genres": {1},
        "songs": {1},
    }

    result = calculate_compatibility(user_a, user_b)

    assert result["data_available"] is True
    assert result["compatibility"] == pytest.approx(75.0)


def test_missing_matching_data():
    result = calculate_compatibility(
        {"artists": set(), "genres": set(), "songs": set()},
        {"artists": {1}, "genres": {1}, "songs": {1}},
    )

    assert result["compatibility"] is None
    assert result["data_available"] is False


def test_listening_summary():
    result = get_listening_summary(make_history())

    assert result["total_listening_records"] == 2
    assert result["total_duration_ms"] == 380000


def test_top_music():
    history = make_history()

    assert get_top_songs(history)[0]["title"] == "Song A"
    assert get_top_artists(history)[0]["name"] == "Artist A"
    assert get_top_genres(history)[0]["name"] == "Pop"


def test_activity_reports():
    history = make_history()

    assert len(get_daily_activity(history)) == 2
    assert len(get_weekly_activity(history)) == 2
    assert len(get_monthly_activity(history)) == 1
