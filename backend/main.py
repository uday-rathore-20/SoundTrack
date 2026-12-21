from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.health import router as health_router
from routes.users import router as users_router

import os

from dotenv import load_dotenv
from starlette.middleware.sessions import SessionMiddleware

load_dotenv()

from routes.spotify import router as spotify_router

app = FastAPI(
    title="SoundTrack API",
    description="Music Analytics and Social Discovery Platform",
    version="1.0.0"
)

app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ["SESSION_SECRET"],
    same_site="lax",
    https_only=False
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/")
def home():
    return {
        "message": "Welcome to SoundTrack API!",
        "status": "Running"
    }

app.include_router(
    health_router,
    prefix="/health",
    tags=["Health"]
)

app.include_router(
    users_router,
    prefix="/users",
    tags=["Users"]
)

app.include_router(
    spotify_router,
    prefix="/spotify",
    tags=["Spotify"]
)
