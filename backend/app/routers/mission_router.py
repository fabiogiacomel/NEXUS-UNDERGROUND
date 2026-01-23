from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.app.database import SessionLocal
from backend.app.models import Mission, Task
from backend.app.schemas.content import MissionRead, MissionCreate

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

@router.post("/mission", response_model=MissionRead)
def create_mission(mission: MissionCreate, db: Session = Depends(get_db)):
    # Check if exists
    existing = db.query(Mission).filter(Mission.id == mission.id).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Mission ID '{mission.id}' already exists")
    
    # Create Mission (only fields present in Schema)
    db_mission = Mission(
        id=mission.id,
        title=mission.title,
        description=mission.description,
        is_active=mission.is_active,
        required_level=mission.required_level,
        type="MAIN" # Default for created via API
    )
    db.add(db_mission)
    db.commit() # Commit to allow FKs
    
    # Create Tasks
    import json
    try:
        current_tasks = []
        for task in mission.tasks:
            # Check if task already exists (Atomic reusability)
            existing_task = db.query(Task).filter(Task.id == task.id).first()
            
            if existing_task:
                # Reuse existing task logic if needed, or update?
                # For now, let's assume we are creating fresh or linking
                current_tasks.append(existing_task)
            else:
                # Create New Task
                new_task = Task(
                    id=task.id,
                    title=task.title,
                    order=task.order,
                    kill_chain_config=task.kill_chain_config
                )
                db.add(new_task)
                current_tasks.append(new_task)
        
        # Associate with Mission (M2M)
        db_mission.tasks = current_tasks
        
        db.commit()
        db.refresh(db_mission)
        return db_mission
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to process mission content: {str(e)}")
