import os
import httpx

from dotenv import load_dotenv
from urllib.parse import urlencode

load_dotenv()

CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")

REDIRECT_URI = os.getenv("SPOTIFY_REDIRECT_URI")

SCOPES = os.getenv(
    "SPOTIFY_SCOPES",
    "user-read-private user-read-email"
)


SPOTIFY_AUTH_URL = "https://accounts.spotify.com/authorize"

SPOTIFY_TOKEN_URL = "https://accounts.spotify.com/api/token"

SPOTIFY_PROFILE_URL = "https://api.spotify.com/v1/me"


def get_authorization_url(state: str):

    params = {
        "client_id": CLIENT_ID,
        "response_type": "code",
        "redirect_uri": REDIRECT_URI,
        "scope": SCOPES,
        "state": state
    }

    return f"{SPOTIFY_AUTH_URL}?{urlencode(params)}"


async def exchange_code_for_token(code: str):

    async with httpx.AsyncClient() as client:

        response = await client.post(
            SPOTIFY_TOKEN_URL,
            data={
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": REDIRECT_URI
            },
            auth=(CLIENT_ID, CLIENT_SECRET)
        )

        response.raise_for_status()

        return response.json()


async def get_spotify_profile(access_token: str):

    async with httpx.AsyncClient() as client:

        response = await client.get(
            SPOTIFY_PROFILE_URL,
            headers={
                "Authorization": f"Bearer {access_token}"
            }
        )

        response.raise_for_status()

        return response.json()
    # ==========================================
# SPOTIFY MUSIC DATA
# ==========================================

async def get_spotify_data(access_token: str, endpoint: str, params=None):

    async with httpx.AsyncClient() as client:

        response = await client.get(
            f"https://api.spotify.com/v1/{endpoint}",
            headers={
                "Authorization": f"Bearer {access_token}"
            },
            params=params
        )

        response.raise_for_status()

        return response.json()


# ==========================================
# RECENTLY PLAYED TRACKS
# ==========================================

async def get_recently_played(access_token: str):

    return await get_spotify_data(
        access_token,
        "me/player/recently-played",
        params={"limit": 20}
    )


# ==========================================
# TOP TRACKS
# ==========================================

async def get_top_tracks(access_token: str):

    return await get_spotify_data(
        access_token,
        "me/top/tracks",
        params={
            "limit": 20,
            "time_range": "medium_term"
        }
    )


# ==========================================
# TOP ARTISTS
# ==========================================

async def get_top_artists(access_token: str):

    return await get_spotify_data(
        access_token,
        "me/top/artists",
        params={
            "limit": 20,
            "time_range": "medium_term"
        }
    )