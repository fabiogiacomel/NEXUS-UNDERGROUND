from fastapi import APIRouter, HTTPException, Depends, Body
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from backend.engine import NexusEngine
from backend.app.database import SessionLocal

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
    engine: NexusEngine = Depends(get_engine)
    # User auth could be injected here via Depends(get_current_user)
):
    """
    Executes a terminal command via REST API (Headless Mode).
    This acts as a bridge to the main NexusEngine.
    """
    
    # We need a Session ID for the engine to track state (Karma, etc.)
    # For now, we use a generic "Headless_User" or derive from Auth token if available.
    # In a real scenario, we'd extract the user ID from the JWT.
    # Let's assume the frontend sends a 'session_id' in headers or we mock it.
    # For simplicity in this protocol, we'll use a fixed ID for the API user 
    # OR we can ask the client to send it.
    
    # IMPROVEMENT: Add session_id to Request if not authenticated
    # But for now, let's use a "REST_OPERATIVE" unique ID or hash of IP.
    sid = "REST_API_USER" # Simplified for this specific user request
    
    try:
        # Ensure Op is registered
        if sid not in engine.active_operatives:
            engine.register_operative(sid, "Ghost_Wired", "00:00:00:00", "127.0.0.1")
            
        # Inject Mission Context if needed (The Engine usually tracks active mission per User, 
        # but currently Engine has GLOBAL active_mission for simplicity. 
        # TODO: checking engine.py... yes, self.active_mission is global.
        # This is fine for single-player dev mode.)
        
        # Execute
        result = await engine.handle_command(sid, data.command)
        
        return CommandResponse(
            output_lines=result.get("lines", []),
            phase_update=result.get("phase_update")
        )
        
    except Exception as e:
        print(f"[GAME API ERROR] {e}")
        return CommandResponse(
            output_lines=[f"KERNEL PANIC: {str(e)}"],
            success=False
        )
