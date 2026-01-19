from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware # [NEW] CORS Support
import socketio
from backend.engine import NexusEngine
from backend.app.database import init_db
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

# Singleton Engine
engine = NexusEngine()

@app.get("/status")
async def status():
    return {"status": "online", "system": "Nexus Core", "architecture": "OPS-STD-v1"}

# Socket.IO Events
@sio.event
async def connect(sid, environ):
    print(f"Operative connected: {sid}")
    engine.register_operative(sid, f"Op_{sid[:4]}")

@sio.event
async def disconnect(sid):
    print(f"Operative disconnected: {sid}")
    engine.remove_operative(sid)

@sio.event
async def terminal_input(sid, data):
    cmd = data.get("cmd")
    if not cmd:
        return
    
    # Process
    response = await engine.handle_command(sid, cmd)
    
    # Send Output
    await sio.emit('terminal_output', {'lines': response['lines']}, to=sid)
    
    # Send Progress Update if check
    if response.get("phase_update"):
         await sio.emit('hud_update', {'msg': f"Phase Updated: {response['phase_update']}"}, to=sid)

