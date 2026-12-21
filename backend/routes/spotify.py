import secrets

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import RedirectResponse

from services.spotify_service import (
    get_authorization_url,
    exchange_code_for_token,
    get_spotify_profile,
    get_recently_played,
    get_top_tracks,
    get_top_artists
)

router = APIRouter()

# Temporary development storage.
# Tokens will later be stored in the database.
TOKEN_STORE = {}


@router.get("/connect")
async def connect_spotify(request: Request):

    state = secrets.token_urlsafe(32)
    session_id = secrets.token_urlsafe(32)

    request.session["spotify_state"] = state
    request.session["spotify_session_id"] = session_id

    authorization_url = get_authorization_url(state)

    return RedirectResponse(authorization_url)


@router.get("/callback")
async def spotify_callback(
    request: Request,
    code: str = None,
    state: str = None,
    error: str = None
):

    if error:
        raise HTTPException(
            status_code=400,
            detail=f"Spotify authorization failed: {error}"
        )

    if not code or not state:
        raise HTTPException(
            status_code=400,
            detail="Missing authorization code or state"
        )

    saved_state = request.session.pop(
        "spotify_state", None
    )

    session_id = request.session.get(
        "spotify_session_id"
    )

    if not saved_state or not secrets.compare_digest(
        saved_state, state
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid OAuth state"
        )

    try:

        token_data = await exchange_code_for_token(code)

        TOKEN_STORE[session_id] = token_data

        profile = await get_spotify_profile(
            token_data["access_token"]
        )

        return {
            "message": "Spotify connected successfully!",
            "spotify_user": {
                "id": profile.get("id"),
                "display_name": profile.get("display_name"),
                "email": profile.get("email"),
                "country": profile.get("country"),
                "product": profile.get("product")
            }
        }

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Unable to complete Spotify connection"
        )


@router.get("/profile")
async def spotify_profile(request: Request):

    session_id = request.session.get(
        "spotify_session_id"
    )

    token_data = TOKEN_STORE.get(session_id)

    if not token_data:
        raise HTTPException(
            status_code=401,
            detail="Connect your Spotify account first"
        )

    try:

        profile = await get_spotify_profile(
            token_data["access_token"]
        )

        return profile

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve Spotify profile"
        )

    # ==========================================
# RECENTLY PLAYED TRACKS
# ==========================================

@router.get("/recently-played")
async def recently_played(request: Request):

    session_id = request.session.get("spotify_session_id")
    token_data = TOKEN_STORE.get(session_id)

    if not token_data:
        raise HTTPException(
            status_code=401,
            detail="Connect your Spotify account first"
        )

    try:
        data = await get_recently_played(
            token_data["access_token"]
        )

        return data

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Unable to fetch recently played tracks"
        )


# ==========================================
# TOP TRACKS
# ==========================================

@router.get("/top-tracks")
async def top_tracks(request: Request):

    session_id = request.session.get("spotify_session_id")
    token_data = TOKEN_STORE.get(session_id)

    if not token_data:
        raise HTTPException(
            status_code=401,
            detail="Connect your Spotify account first"
        )

    try:
        data = await get_top_tracks(
            token_data["access_token"]
        )

        return data

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Unable to fetch top tracks"
        )


# ==========================================
# TOP ARTISTS
# ==========================================

@router.get("/top-artists")
async def top_artists(request: Request):

    session_id = request.session.get("spotify_session_id")
    token_data = TOKEN_STORE.get(session_id)

    if not token_data:
        raise HTTPException(
            status_code=401,
            detail="Connect your Spotify account first"
        )

    try:
        data = await get_top_artists(
            token_data["access_token"]
        )

        return data

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Unable to fetch top artists"
        )