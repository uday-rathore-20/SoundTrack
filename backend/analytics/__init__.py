
from backend.analytics.matching import (
    jaccard_similarity,
    cosine_similarity,
    calculate_compatibility,
    get_matching_users,
)

from backend.analytics.statistics import (
    get_listening_summary,
    get_top_songs,
    get_top_artists,
    get_top_genres,
)

from backend.analytics.reports import (
    get_daily_activity,
    get_weekly_activity,
    get_monthly_activity,
)

from backend.analytics.profiles import (
    generate_music_profile,
)

from backend.analytics.service import (
    get_analytics_summary,
    get_top_artists as get_user_top_artists,
    get_top_songs as get_user_top_songs,
    get_weekly_statistics,
    get_matching_recommendations,
)

__all__ = [
    "jaccard_similarity",
    "cosine_similarity",
    "calculate_compatibility",
    "get_matching_users",
    "get_listening_summary",
    "get_top_songs",
    "get_top_artists",
    "get_top_genres",
    "get_daily_activity",
    "get_weekly_activity",
    "get_monthly_activity",
    "generate_music_profile",
    "get_analytics_summary",
    "get_user_top_artists",
    "get_user_top_songs",
    "get_weekly_statistics",
    "get_matching_recommendations",
]
