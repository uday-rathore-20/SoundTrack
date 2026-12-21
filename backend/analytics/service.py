from backend.models.preferences import UserPreference
from backend.crud import (
    get_user_by_id,
    get_user_listening_history,
    get_all_users,
)

from backend.analytics.statistics import (
    get_listening_summary,
    get_top_artists as calculate_top_artists,
    get_top_songs as calculate_top_songs,
)

from backend.analytics.reports import get_weekly_activity

from backend.analytics.matching import get_matching_users


def _get_history(db, user_id):
    user = get_user_by_id(db, user_id)

    if user is None:
        return None, None

    history = get_user_listening_history(db, user_id)

    return user, history


def get_analytics_summary(db, user_id):
    """Return a user's listening summary."""
    user, history = _get_history(db, user_id)

    if user is None:
        return None

    return {
        "user_id": user_id,
        "username": user.username,
        **get_listening_summary(history),
        "data_available": len(history) > 0,
    }


def get_top_artists(db, user_id, limit=5):
    """Return a user's most-played artists."""
    user, history = _get_history(db, user_id)

    if user is None:
        return None

    return calculate_top_artists(history, limit)


def get_top_songs(db, user_id, limit=5):
    """Return a user's most-played songs."""
    user, history = _get_history(db, user_id)

    if user is None:
        return None

    return calculate_top_songs(history, limit)


def get_weekly_statistics(db, user_id):
    """Return weekly listening activity."""
    user, history = _get_history(db, user_id)

    if user is None:
        return None

    return get_weekly_activity(history)


def get_matching_recommendations(
    db,
    user_id,
    weights=None,
):
    """Return ranked music-compatible users."""
    current_user = get_user_by_id(db, user_id)

    if current_user is None:
        return None

    users = get_all_users(db)

    user_ids = [user.id for user in users]

    preference_records = (
        db.query(UserPreference)
        .filter(UserPreference.user_id.in_(user_ids))
        .all()
        if user_ids else []
    )

    preferences_by_user = {}

    for preference in preference_records:
        preferences_by_user.setdefault(
            preference.user_id, []
        ).append(preference)

    return get_matching_users(
        current_user=current_user,
        users=users,
        preferences=preferences_by_user,
        weights=weights,
    )