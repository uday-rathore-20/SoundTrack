from fastapi import APIRouter

router = APIRouter()

@router.get("/")
def health_check():
    return {
        "status": "healthy",
        "message": "SoundTrack backend is running!"
    }