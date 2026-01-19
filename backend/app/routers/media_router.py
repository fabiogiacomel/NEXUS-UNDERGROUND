from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.database import SessionLocal
from backend.app.models.media import MediaTrack

router = APIRouter(
    prefix="/api/tracks",
    tags=["media"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/")
def get_playlist(db: Session = Depends(get_db)):
    # In a real game, filter by what the user has unlocked.
    # For now, return all non-hidden tracks or all tracks.
    tracks = db.query(MediaTrack).all()
    return tracks
