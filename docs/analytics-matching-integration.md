
# SoundTrack Analytics and Matching

## 1. Overview

This module provides:
- Music analytics
- Music taste profiles
- Music matching between users
- Listening statistics

## 2. Available Functions

All functions require a database session (`db`).

### Analytics Summary

```python
from backend.analytics.service import get_analytics_summary

result = get_analytics_summary(db, user_id)
```

Returns total plays and listening duration.

### Top Artists

```python
from backend.analytics.service import get_top_artists

result = get_top_artists(db, user_id)
```

Returns the user's most-played artists.

### Top Songs

```python
from backend.analytics.service import get_top_songs

result = get_top_songs(db, user_id)
```

Returns the user's most-played songs.

### Weekly Statistics

```python
from backend.analytics.service import get_weekly_statistics

result = get_weekly_statistics(db, user_id)
```

Returns weekly listening activity.

### Matching Recommendations

```python
from backend.analytics.service import get_matching_recommendations

result = get_matching_recommendations(db, user_id)
```

Returns users with similar music tastes.

Each recommendation contains:
- User ID
- Username
- Compatibility score (0–100)
- Common artists
- Common genres
- Common songs
- Match explanation

### Music Taste Profile

```python
from backend.analytics.profiles import generate_music_profile

profile = generate_music_profile(db, user_id)
```

Returns favourite artists, genres, songs and listening statistics.

## 3. Matching Algorithm

The system uses Jaccard similarity.

Default weights:

| Category | Weight |
|---|---:|
| Artists | 50% |
| Genres | 30% |
| Songs | 20% |

The algorithm:
- Removes duplicate music IDs.
- Excludes the current user.
- Prevents duplicate recommendations.
- Supports custom weights.
- Handles missing data.
- Returns compatibility from 0 to 100.

Missing categories are skipped. Scores based on limited data should be interpreted carefully.

## 4. Database Requirements

The module uses existing database models:

- User
- Song
- Artist
- Genre
- ListeningHistory
- UserPreference

Listening history and available artist and genre information are required for useful results.

## 5. Integration Instructions

Member 1 can import these functions into existing FastAPI routes:

```python
from backend.analytics.service import (
    get_analytics_summary,
    get_top_artists,
    get_top_songs,
    get_weekly_statistics,
    get_matching_recommendations,
)
```

Use the existing database session and authentication system.

Do not create duplicate API routes.

## 6. Limitations

- Results depend on available listening history.
- Missing Spotify data cannot be invented.
- Profiles use saved database data.
- Preference distribution is calculated from returned top-item counts. It is not an official Spotify metric.
- Matching scores indicate music similarity, not guaranteed friendship or compatibility.

## 7. Testing

Run all tests using:

```powershell
python -m pytest -v
```
