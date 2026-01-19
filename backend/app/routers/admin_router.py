from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from backend.app.database import SessionLocal
from backend.app.models import Operative, MissionLog
from backend.app.schemas.dashboard import OperativePublicStatus
from backend.engine import NexusEngine

router = APIRouter(
    prefix="/api/v1/shadow",
    tags=["Shadow Dashboard"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/metrics")
def get_metrics():
    return {"status": "ok"} # Placeholder

# [NEW] SHADOW OPS (Mobile)
from backend.app.models import KarmaLog
import datetime

@router.get("/ops/live")
def get_shadow_live_feed(db: Session = Depends(get_db)):
    """
    Returns operatives with Karma bar and recent logs.
    """
    # 1. Operatives
    ops = db.query(Operative).all()
    op_data = []
    for op in ops:
        op_data.append({
            "id": op.id,
            "nickname": op.nickname,
            "status": op.status, # ACTIVE, REDEMPTION
            "karma": op.karma_score,
            "alignment": op.alignment
        })
        
    # 2. Live Logs (Last 10)
    logs = db.query(KarmaLog).order_by(KarmaLog.timestamp.desc()).limit(10).all()
    log_data = []
    for l in logs:
        # Fetch nickname (inefficient but simple for now)
        nick = "Unknown"
        agent = db.query(Operative).filter(Operative.id == l.operative_id).first()
        if agent: nick = agent.nickname
            
        log_data.append({
            "id": l.id,
            "message": f"{nick}: {l.description} ({l.karma_change})",
            "type": "CRITICAL" if l.karma_change < 0 else "INFO",
            "timestamp": l.timestamp.isoformat()
        })
        
    return {"roster": op_data, "feed": log_data}

from pydantic import BaseModel
class JudgeRequest(BaseModel):
    action: str # "KARMA_BOOST", "KARMA_PENALTY", "REDEMPTION", "RESTORE"
    amount: int = 10

@router.post("/ops/{op_id}/judge")
def judge_operative(op_id: str, req: JudgeRequest, db: Session = Depends(get_db)):
    op = db.query(Operative).filter(Operative.id == op_id).first()
    if not op:
        return {"error": "Operative not found"}
        
    # Logic
    if req.action == "KARMA_BOOST":
        op.update_karma(req.amount)
        log_desc = "Recompensa Administrativa"
        k_change = req.amount
        
    elif req.action == "KARMA_PENALTY":
        op.update_karma(-req.amount)
        log_desc = "Punição Administrativa"
        k_change = -req.amount
        
    elif req.action == "REDEMPTION":
        op.status = "REDEMPTION"
        op.karma_score = 0 # Force reset
        log_desc = "Julgamento Final: Redenção"
        k_change = -100
        
    elif req.action == "RESTORE":
        op.status = "ACTIVE"
        op.karma_score = 50
        log_desc = "Clemência Administrativa"
        k_change = 50
        
    # Audit
    log = KarmaLog(
        operative_id=op.id,
        action_code="ADMIN_JUDGEMENT",
        karma_change=k_change,
        description=log_desc
    )
    db.add(log)
    db.commit()
    
    return {"status": "JUDGED", "new_karma": op.karma_score, "new_status": op.status}

@router.post("/kick")
def kick_operative(sid: str):
    engine = NexusEngine()
    engine.freeze_operative(sid)
    return {"status": "KICKED", "sid": sid}

@router.post("/restore")
def restore_operative(sid: str):
    engine = NexusEngine()
    engine.unfreeze_operative(sid)
    return {"status": "RESTORED", "sid": sid}
    return {"status": "RESTORED", "sid": sid}

from backend.app.schemas.content import MissionCreate, MissionRead
from backend.app.models import Mission, Task as DBTask

@router.post("/mission", response_model=MissionRead)
def create_mission(mission: MissionCreate, db: Session = Depends(get_db)):
    # Check if exists
    existing = db.query(Mission).filter(Mission.id == mission.id).first()
    if existing:
        return existing
        
    db_mission = Mission(
        id=mission.id,
        title=mission.title,
        description=mission.description,
        required_level=mission.required_level,
        is_active=mission.is_active
    )
    db.add(db_mission)
    
    for t in mission.tasks:
        db_task = DBTask(
            id=t.id,
            mission_id=mission.id,
            title=t.title,
            order=t.order,
            kill_chain_config=t.kill_chain_config
        )
        db.add(db_task)
        
    db.commit()
    db.refresh(db_mission)
    return db_mission
