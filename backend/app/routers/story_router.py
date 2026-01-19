from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from backend.app.database import SessionLocal
from backend.app.models import Operative, Mission, StoryNode, StoryProgress, Unit
from backend.engine import NexusEngine
from pydantic import BaseModel
from typing import List, Optional
import uuid

router = APIRouter(
    prefix="/api/v1/story",
    tags=["Story Orchestration"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- SCHEMAS ---
class NodeUpdate(BaseModel):
    id: str
    position_x: Optional[float] = None
    position_y: Optional[float] = None
    status: Optional[str] = None # LOCKED, ACTIVE, COMPLETED
    unit_id: Optional[str] = None # Required for Status updates

# --- HELPER ---
def ensure_default_unit(db: Session):
    """Ensures there's at least one Unit for the system to function."""
    unit = db.query(Unit).first()
    if not unit:
        unit = Unit(
            id="unit_alpha",
            callsign="Alpha Primus",
            access_code="NEXUS-01"
        )
        db.add(unit)
        db.commit()
    return unit

# --- ENDPOINTS ---

@router.get("/graph")
def get_story_graph(unit_id: Optional[str] = None, db: Session = Depends(get_db)):
    """
    Returns graph data.
    - Layout (X/Y) comes from StoryNode (Global).
    - Status comes from StoryProgress (Unit-Specific).
    """
    # 0. Context Resolution
    if not unit_id:
        target_unit = ensure_default_unit(db)
        unit_id = target_unit.id
    else:
        target_unit = db.query(Unit).filter(Unit.id == unit_id).first()
        if not target_unit:
            raise HTTPException(404, "Unit not found")

    # 1. Sync Nodes (Global Definition)
    missions = db.query(Mission).all()
    existing_nodes = {n.mission_id: n for n in db.query(StoryNode).filter(StoryNode.mission_id != None).all()}
    
    for i, m in enumerate(missions):
        if m.id not in existing_nodes:
            new_node = StoryNode(
                id=f"node_{m.id}",
                mission_id=m.id,
                position_x=100.0 + (i * 150.0),
                position_y=100.0 + (i % 2 * 100.0),
                connections=[]
            )
            db.add(new_node)
    db.commit()

    # 2. Sync Progress (Unit Specific)
    all_nodes = db.query(StoryNode).all()
    progress_map = {p.node_id: p for p in db.query(StoryProgress).filter(StoryProgress.unit_id == unit_id).all()}
    
    for node in all_nodes:
        if node.id not in progress_map:
            # Default state
            new_prog = StoryProgress(
                unit_id=unit_id,
                node_id=node.id,
                status="LOCKED" 
            )
            db.add(new_prog)
            progress_map[node.id] = new_prog # Optimistic add
    db.commit()

    # 3. Calculate Population (Unit Specific)
    # Count operatives in this unit at each node
    operatives = db.query(Operative).filter(Operative.unit_id == unit_id).all()
    pop_map = {}
    for op in operatives:
        if op.current_story_node:
            pop_map[op.current_story_node] = pop_map.get(op.current_story_node, 0) + 1

    # 4. Build Response
    graph_nodes = []
    graph_edges = []
    
    for n in all_nodes:
        # Get Status from Progress
        prog = progress_map.get(n.id)
        current_status = prog.status if prog else "LOCKED"
        
        # Get Label
        label = n.id
        if n.mission:
            label = n.mission.title
            
        graph_nodes.append({
            "id": n.id,
            "position": {"x": n.position_x, "y": n.position_y},
            "data": { 
                "label": label, 
                "status": current_status,
                "population": pop_map.get(n.id, 0),
                "mission_id": n.mission_id 
            },
            "type": "custom"
        })
        
        # Edges
        if n.connections:
            for target_id in n.connections:
                graph_edges.append({
                    "id": f"e{n.id}-{target_id}",
                    "source": n.id,
                    "target": target_id,
                    "animated": True if current_status == "ACTIVE" else False
                })

    return {"nodes": graph_nodes, "edges": graph_edges, "unit_id": unit_id}

@router.post("/update")
def update_node(update: NodeUpdate, db: Session = Depends(get_db)):
    # 1. Update Global Layout (if X/Y provided)
    if update.position_x is not None or update.position_y is not None:
        node = db.query(StoryNode).filter(StoryNode.id == update.id).first()
        if node:
            if update.position_x is not None: node.position_x = update.position_x
            if update.position_y is not None: node.position_y = update.position_y
            db.add(node)
    
    # 2. Update Unit Progress (if Status provided)
    if update.status:
        # Default to Alpha if no unit provided (simulating single-player simplicity for now)
        target_unit_id = update.unit_id
        if not target_unit_id:
             target_unit = ensure_default_unit(db)
             target_unit_id = target_unit.id
             
        prog = db.query(StoryProgress).filter(
            StoryProgress.node_id == update.id,
            StoryProgress.unit_id == target_unit_id
        ).first()
        
        if prog:
            prog.status = update.status
            db.add(prog)
            
    db.commit()
    return {"status": "updated"}

@router.post("/connect")
def connect_nodes(source: str, target: str, db: Session = Depends(get_db)):
    node = db.query(StoryNode).filter(StoryNode.id == source).first()
    if not node:
        raise HTTPException(status_code=404, detail="Source node not found")
        
    current_conns = list(node.connections) if node.connections else []
    if target not in current_conns:
        current_conns.append(target)
        node.connections = current_conns
        db.commit()
        
    return {"status": "connected"}
