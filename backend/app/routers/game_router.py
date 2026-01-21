from fastapi import APIRouter, HTTPException, Depends, Body
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from backend.engine import NexusEngine
from backend.app.database import SessionLocal, get_db
from sqlalchemy.orm import Session

router = APIRouter(
    prefix="/api/v1/game",
    tags=["Game Logic"]
)

# Request Models
class CommandRequest(BaseModel):
    mission_id: str
    command: str
    context: Optional[Dict[str, Any]] = {}

# Response Models
class CommandResponse(BaseModel):
    output_lines: List[str]
    phase_update: Optional[str] = None
    success: bool = True # Generic success flag

# Dependencies
def get_engine():
    return NexusEngine() # Singleton

@router.post("/command", response_model=CommandResponse)
async def execute_command(
    data: CommandRequest, 
    engine: NexusEngine = Depends(get_engine),
    db: Session = Depends(get_db) # [BRAIN TRANSPLANT] Inject DB Session
):
    """
    Executes a terminal command via REST API (Headless Mode).
    State is now fully persistent in DB.
    """
    # 1. Resolve Identity
    # In a real scenario, jwt -> user_id
    # For now, we look for a "REST_API_USER" or use the one provided in context/headers?
    # Let's assume we use a fixed ID for the API testing or fallback.
    # To make 'debug_suite.py' work (which doesn't send auth headers yet), we mock it.
    
    sid = "REST_API_USER"
    
    try:
        # 2. Load Operative State from DB
        from backend.app.models import Operative
        op = db.query(Operative).filter(Operative.id == sid).first()
        
        if not op:
            # Auto-Register for REST Logic (similar to Register Router but simplified)
            # This creates the persistence record.
            print(f"[GAME] Auto-Registering {sid}...")
            op = Operative(id=sid, nickname="Ghost_Wired", mac_address="00:00:00:00:REST", ip_address="127.0.0.1")
            db.add(op)
            db.commit()
            db.refresh(op)
            
        # 3. Execute Command in Engine (Stateless)
        # Pass the ORM object 'op' and the 'db' session for logging.
        result = await engine.handle_command(op, data.command, db)
        
        # 4. Persistence
        # Engine modifies 'op' (karma, task_state) and adds logs to 'db'.
        # We must commit to save changes.
        db.commit()
        
        return CommandResponse(
            output_lines=result.get("lines", []),
            phase_update=result.get("phase_update")
        )
        
    except Exception as e:
        print(f"[GAME API ERROR] {e}")
        db.rollback()
        return CommandResponse(
            output_lines=[f"KERNEL PANIC: {str(e)}"],
            success=False
        )
