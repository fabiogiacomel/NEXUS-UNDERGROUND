from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from backend.app.database import SessionLocal
from backend.app.models import Mission, Task
from backend.app.schemas.content import MissionRead

router = APIRouter(
    prefix="/api/v1/ops",
    tags=["Operations"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/missions", response_model=List[MissionRead])
def get_missions(db: Session = Depends(get_db)):
    """
    Returns all active missions and their tasks.
    In the future, filter by operative level/progress.
    """
    missions = db.query(Mission).filter(Mission.is_active == True).all()
    
    # Sorting logic could go here, for now rely on DB default or strict ordering
    return missions

@router.get("/mission/{mission_id}", response_model=MissionRead)
def get_mission_details(mission_id: str, db: Session = Depends(get_db)):
    return db.query(Mission).filter(Mission.id == mission_id).first()
