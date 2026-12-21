from types import SimpleNamespace

import pytest

from backend.analytics import profiles


def test_generate_music_profile_no_history(monkeypatch):
    user = SimpleNamespace(id=1, username="alpha")

    monkeypatch.setattr(
        profiles,
        "get_user_by_id",
        lambda db, user_id: user,
    )

    monkeypatch.setattr(
        profiles,
        "get_user_listening_history",
        lambda db, user_id: [],
    )

    result = profiles.generate_music_profile(
        db=None,
        user_id=1,
    )

    assert result["user_id"] == 1
    assert result["username"] == "alpha"
    assert result["favourite_artists"] == []
    assert result["favourite_genres"] == []
    assert result["favourite_songs"] == []
    assert result["data_available"] is False


def test_generate_music_profile_unknown_user(monkeypatch):
    monkeypatch.setattr(
        profiles,
        "get_user_by_id",
        lambda db, user_id: None,
    )

    result = profiles.generate_music_profile(
        db=None,
        user_id=999,
    )

    assert result is None


def test_generate_music_profile_invalid_limit():
    with pytest.raises(ValueError):
        profiles.generate_music_profile(
            db=None,
            user_id=1,
            limit=0,
        )