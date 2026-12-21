from types import SimpleNamespace

from backend.analytics import service


def test_analytics_summary_no_history(monkeypatch):
    user = SimpleNamespace(id=1, username="alpha")

    monkeypatch.setattr(
        service,
        "get_user_by_id",
        lambda db, user_id: user,
    )

    monkeypatch.setattr(
        service,
        "get_user_listening_history",
        lambda db, user_id: [],
    )

    result = service.get_analytics_summary(None, 1)

    assert result["user_id"] == 1
    assert result["data_available"] is False


def test_analytics_summary_unknown_user(monkeypatch):
    monkeypatch.setattr(
        service,
        "get_user_by_id",
        lambda db, user_id: None,
    )

    assert service.get_analytics_summary(None, 999) is None


def test_top_artists_no_history(monkeypatch):
    user = SimpleNamespace(id=1, username="alpha")

    monkeypatch.setattr(service, "get_user_by_id", lambda db, user_id: user)
    monkeypatch.setattr(service, "get_user_listening_history", lambda db, user_id: [])

    assert service.get_top_artists(None, 1) == []


def test_top_songs_no_history(monkeypatch):
    user = SimpleNamespace(id=1, username="alpha")

    monkeypatch.setattr(service, "get_user_by_id", lambda db, user_id: user)
    monkeypatch.setattr(service, "get_user_listening_history", lambda db, user_id: [])

    assert service.get_top_songs(None, 1) == []


def test_weekly_statistics_no_history(monkeypatch):
    user = SimpleNamespace(id=1, username="alpha")

    monkeypatch.setattr(service, "get_user_by_id", lambda db, user_id: user)
    monkeypatch.setattr(service, "get_user_listening_history", lambda db, user_id: [])

    assert service.get_weekly_statistics(None, 1) == []