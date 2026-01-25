from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware # [NEW] CORS Support
import socketio

from backend.app.database import init_db, SessionLocal
from backend.seeder import seed_db
from backend.app.routers import mission_router, auth_router, admin_router

# Initialize Database Table
init_db()
seed_db() # Inject Content (NHS)

# FastAPI app
app = FastAPI()

# [NEW] Enable CORS for Mobile Access (0.0.0.0)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers (OPS-STD-v1)
app.include_router(mission_router)
app.include_router(auth_router) # Includes /api/v1/auth AND Genesis Adapters
app.include_router(admin_router)
from backend.app.routers import story_router, chat_router
app.include_router(story_router.router)
app.include_router(chat_router.router)
from backend.app.routers import unit_router
app.include_router(unit_router.router)
from backend.app.routers import media_router
app.include_router(media_router.router)
from backend.app.routers import game_router
app.include_router(game_router.router)
from backend.app.routers import library_router
app.include_router(library_router.router)

# [NEW] Media Server (The Vault)
# Serves video (Sora/Veo) and audio (Suno/ElevenLabs) from local volume
import os
media_path = "media"
if not os.path.exists(media_path):
    os.makedirs(media_path, exist_ok=True)
app.mount("/media", StaticFiles(directory=media_path), name="media")

# Socket.IO app
sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')
socket_app = socketio.ASGIApp(sio, app)

# Singleton Engine (Kernel)
from backend.nexus.core.kernel import NexusKernel
engine = NexusKernel()

@app.get("/status")
async def status():
    return {"status": "online", "system": "Nexus Core", "architecture": "OPS-STD-v1"}

# Socket.IO Events
# Socket.IO Events
@sio.event
async def connect(sid, environ):
    print(f"Operative connected: {sid}")
    # [BRAIN TRANSPLANT] Register Session in DB if needed, or just allow connection.
    # We can create a temporary operative record here if one doesn't exist.
    db = SessionLocal()
    try:
        from backend.app.models import Operative
        op = db.query(Operative).filter(Operative.id == sid).first()
        if not op:
            op = Operative(id=sid, nickname=f"Op_{sid[:4]}", status="CIVILIAN")
            db.add(op)
            db.commit()
    except Exception as e:
        print(f"Connect Error: {e}")
    finally:
        db.close()

@sio.event
async def disconnect(sid):
    print(f"Operative disconnected: {sid}")
    # Stateless: We don't need to remove from memory.
    # Optional: Log disconnect in DB.

@sio.event
async def terminal_input(sid, data):
    cmd = data.get("cmd")
    if not cmd:
        return
    
    db = SessionLocal()
    try:
        from backend.app.models import Operative
        # Load State
        op = db.query(Operative).filter(Operative.id == sid).first()
        if not op:
             # Should have been created on connect, but safety net:
             op = Operative(id=sid, nickname=f"Op_{sid[:4]}")
             db.add(op)
             db.commit()
        
        print(f"--- TERMINAL INPUT DEBUG ---")
        print(f"SID: {sid}")
        print(f"OP: {op.nickname} | STATUS: {op.status}")
        print(f"CMD RAW: '{cmd}'")
        
        # Process (Stateless)
        response = await engine.input(cmd, op, db)
        
        # Save State
        db.commit()
        
        # Send Output
        await sio.emit('terminal_output', {'lines': response['lines']}, to=sid)
        
        # Send Progress Update if check
        if response.get("phase_update"):
             await sio.emit('hud_update', {'msg': f"Phase Updated: {response['phase_update']}"}, to=sid)
             
    except Exception as e:
        print(f"Socket Error: {e}")
        db.rollback()
        await sio.emit('terminal_output', {'lines': [f"KERNEL ERROR: {e}"]}, to=sid)
    finally:
        db.close()

