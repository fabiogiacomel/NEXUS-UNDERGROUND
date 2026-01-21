from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from backend.app.database import SessionLocal
from backend.app.models import Operative, Alignment
from backend.app.schemas.uplink import TokenHandshake
from backend.engine import NexusEngine # Eventually replace with direct DB calls if Engine is deprecated

router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Engine removed from Auth - we use DB only for registration.
# (If we need engine later, import it properly)

@router.post("/handshake")
async def handshake(data: TokenHandshake):
    """
    Validates mobile device handshake.
    """
    # Simply simulate success for now, or match existing logic
    return {"status": "CONNECTED", "session_id": data.mac_address} # Using MAC as SID for simplicity

@router.post("/register")
async def register(request: Request, nickname: str, mac_address: str, db: Session = Depends(get_db)):
    """
    Register a new operative or return existing one.
    Handles device collision by updating nickname if device exists.
    Captures Client IP.
    """
    client_ip = request.client.host
    print(f"[DEBUG] Register Request: {nickname} @ {mac_address} [{client_ip}]")
    try:
        # 1. Check by Device Fingerprint (MAC) first
        existing_op_by_mac = db.query(Operative).filter(Operative.mac_address == mac_address).first()
        
        if existing_op_by_mac:
            print(f"[DEBUG] Device recognized as {existing_op_by_mac.nickname}. Updating/Reconnecting.")
            
            # If nickname is different, check if the NEW nickname is taken by someone else
            if existing_op_by_mac.nickname != nickname:
                nick_taken = db.query(Operative).filter(Operative.nickname == nickname).first()
                if nick_taken:
                     raise HTTPException(status_code=400, detail="Nickname already taken by another operative")
                
                # Update Nickname
                existing_op_by_mac.nickname = nickname
                db.commit()
                db.refresh(existing_op_by_mac)
                return {"status": "RENAMED", "operative_id": existing_op_by_mac.id, "nickname": nickname}
            
            return {"status": "RECONNECTED", "operative_id": existing_op_by_mac.id, "nickname": existing_op_by_mac.nickname}

        # 2. Check by Nickname (New Device, but Nickname might be taken)
        op = db.query(Operative).filter(Operative.nickname == nickname).first()
        
        if op:
             # Nickname exists but MAC didn't match (handled above)
             raise HTTPException(status_code=400, detail="Nickname already taken")
             
        # 3. Create New Operative
        # Check reserved names
        if any(x in nickname.lower() for x in ['admin', 'root']):
             raise HTTPException(status_code=400, detail="Forbidden Nickname")
        
        # Assign to Default Unit
        try:
             from backend.app.models import Unit
             unit = db.query(Unit).first() # Default to first created (Alpha)
             unit_id = unit.id if unit else None
        except Exception:
             unit_id = None
             
        op = Operative(nickname=nickname, mac_address=mac_address, unit_id=unit_id, ip_address=client_ip)
        db.add(op)
        db.commit()
        db.refresh(op)
        return {"status": "CREATED", "operative_id": op.id, "nickname": op.nickname}

    except HTTPException as he:
        # Pass through HTTP Exceptions (400, etc)
        raise he
    except Exception as e:
        print(f"[REGISTER ERROR] {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Registry Error: {str(e)}")

# --- GENESIS PROTOCOL ADAPTERS ---
# Porting logic from main.py to maintain compatibility with Frontend V1

@router.get("/qrcode")
async def get_qrcode():
    import qrcode
    from io import BytesIO
    from fastapi.responses import StreamingResponse
    
    wifi_data = "WIFI:S:NEXUS_UNDERGROUND;T:WPA;P:liberdade_etica;;"
    img = qrcode.make(wifi_data)
    buf = BytesIO()
    img.save(buf)
    buf.seek(0)
    return StreamingResponse(buf, media_type="image/png")

# --- UPLINK PROTOCOL V2 (TUI STANDARDS) ---

@router.post("/choice")
async def make_choice(data: dict):
    # { "choice": "RED" | "BLUE", "session_id": "..." }
    choice = data.get("choice")
    if choice == "BLUE":
        return {"status": "REJECTED", "message": "Conexão Encerrada pelo Usuário."}
    return {"status": "ACCEPTED", "message": "Bem-vindo ao Deserto do Real."}

# Alias for legacy compatibility if any
@router.post("/pill")
async def legacy_pill(data: dict):
    return await make_choice(data)

@router.post("/restore")
async def restore_session(data: dict, db: Session = Depends(get_db)):
    """
    Validates a stored session (operative_id + nickname).
    Used for Auto-Login.
    """
    op_id = data.get("operative_id")
    nickname = data.get("nickname")
    
    if not op_id or not nickname:
        raise HTTPException(status_code=400, detail="Invalid Session Data")
        
    op = db.query(Operative).filter(Operative.id == op_id, Operative.nickname == nickname).first()
    
    if not op:
        raise HTTPException(status_code=401, detail="Session Expired or Invalid")
        
    return {"status": "RESTORED", "operative_id": op.id, "nickname": op.nickname, "unit_id": op.unit_id}

@router.post("/verify")
async def verify_recruitment(data: dict, db: Session = Depends(get_db)):
    # { "input": "NEXUS", "session_id": "sid_..." }
    user_input = data.get("input", "").upper().strip()
    session_id = data.get("session_id") # This is actually mac_address/id in current flow
    
    if user_input == "NEXUS":
        # 1. Identify Operative
        # Our frontend sends mac_address as session_id during register handshake
        # But here we ideally want the operative ID.
        # Let's assume session_id is either ID or MAC.
        op = db.query(Operative).filter(
            (Operative.mac_address == session_id) | (Operative.id == session_id)
        ).first()
        
        target_route = "/dashboard" # Default fallback
        
        if op and op.unit_id:
            # 2. Find First Active Node for this Unit
            from backend.app.models import StoryProgress, StoryNode
            
            # Priority: Active > Completed (Resume) > Locked
            active_prog = db.query(StoryProgress).filter(
                StoryProgress.unit_id == op.unit_id,
                StoryProgress.status == "ACTIVE"
            ).first()
            
            if active_prog:
                # 3. Update Operative Context
                op.current_story_node = active_prog.node_id
                db.add(op)
                db.commit()
                
                # 4. Determine Route
                # If node is linked to a mission, go to mission view
                node = db.query(StoryNode).filter(StoryNode.id == active_prog.node_id).first()
                if node and node.mission_id:
                     target_route = f"/mission/{node.mission_id}"
                
        return {"status": "GRANTED", "redirect": target_route}
        
    return {"status": "DENIED", "message": "Padrão Incorreto."}

