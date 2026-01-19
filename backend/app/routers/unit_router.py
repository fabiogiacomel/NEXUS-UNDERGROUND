from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
import io
import qrcode
from backend.app.database import SessionLocal
from backend.app.models import Unit, Mission, StoryProgress, StoryNode

router = APIRouter(
    prefix="/api/v1/conductor",
    tags=["Conductor"]
)

class UnitCreate(BaseModel):
    callsign: str
    access_code: str

class UnitRead(BaseModel):
    id: str
    callsign: str
    access_code: str
    current_mission: str = "NONE"

    class Config:
        from_attributes = True

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- UNIT MANAGEMENT ---

@router.post("/units", response_model=UnitRead)
def create_unit(unit: UnitCreate, db: Session = Depends(get_db)):
    # Generate ID slug
    slug = "unit_" + unit.callsign.lower().replace(" ", "_")
    
    if db.query(Unit).filter(Unit.id == slug).first():
        raise HTTPException(status_code=400, detail="Unit already exists")
    
    new_unit = Unit(id=slug, callsign=unit.callsign, access_code=unit.access_code)
    db.add(new_unit)
    db.commit()
    return new_unit

@router.get("/units", response_model=List[UnitRead])
def list_units(db: Session = Depends(get_db)):
    return db.query(Unit).all()

# --- MISSION CONTROL ---

class MissionActivation(BaseModel):
    mission_id: str

@router.post("/units/{unit_id}/deploy", response_model=dict)
def deploy_mission(unit_id: str, activation: MissionActivation, db: Session = Depends(get_db)):
    unit = db.query(Unit).filter(Unit.id == unit_id).first()
    if not unit:
        raise HTTPException(404, "Unit not found")
        
    mission = db.query(Mission).filter(Mission.id == activation.mission_id).first()
    if not mission:
        raise HTTPException(404, "Mission not found")
        
    # LOGIC:
    # 1. Find the StoryNode associated with this Mission (Mocking this mapping for now, or using straight Mission ID)
    # For MVP, we just assume the Mission ID *IS* the Node ID conceptually or we just set a global state.
    # But wait, StoryProgress links Unit -> Node.
    # Let's find the Node that triggers this mission. 
    # For now, let's create a StoryProgress record that says "ACTIVE".
    
    # Check if a progress record exists for this unit
    # This part depends on how tightly coupled StoryNode is to Mission. 
    # Assuming Node 1 -> Mission Genesis.
    
    print(f"[CONDUCTOR] Deploying {mission.title} for {unit.callsign}")
    
    return {"status": "DEPLOYED", "unit": unit.callsign, "mission": mission.title}


# --- QR CODE ---

@router.get("/qrcode")
def generate_qr(url: str):
    """
    Generates a QR Code for the given URL.
    Used to display the join link on the projector.
    """
    img = qrcode.make(url)
    buf = io.BytesIO()
    img.save(buf)
    buf.seek(0)
    return Response(content=buf.getvalue(), media_type="image/png")
