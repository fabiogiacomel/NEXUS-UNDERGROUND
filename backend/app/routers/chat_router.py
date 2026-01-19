import os
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from backend.ai_core import NexusNPC
from backend.app.database import SessionLocal
from backend.app.database import SessionLocal
from backend.app.models import Mission
from backend.app.models.media import MediaTrack

router = APIRouter(
    prefix="/api/v1/chat",
    tags=["Chat"]
)

class ChatRequest(BaseModel):
    mission_id: Optional[str] = None # Operation Context
    message: str
    context: Optional[Dict[str, Any]] = {}

# Singleton AI Engine
ai_engine = NexusNPC(ai_host="http://localhost:11434") 

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/interact")
async def interact(data: ChatRequest, db = Depends(get_db)):
    """
    Interact with Nexus Zero (The Oracle).
    Context is derived from the active mission.
    """
    
    system_prompt = "Você é Nexus Zero, a IA do sistema. Responda de forma técnica."
    
    # 1. Enrich Context with Mission Intel if available
    if data.mission_id:
        mission = db.query(Mission).filter(Mission.id == data.mission_id).first()
        if mission:
            # We can store specific "NPC Prompts" in the DB later.
            # For now, we derive it or hardcode the Oracle persona for missions.
            
            # Special handling for Caesar Cipher (Simulated Dynamic Prompt logic)
            if mission.id == "op_caesar_cipher":
                system_prompt = (
                    "Você é Nexus Zero, o Oráculo Criptográfico. "
                    "O usuário está tentando quebrar uma Cifra de César. "
                    "NUNCA dê a chave (shift) diretamente. "
                    "Se o usuário perguntar 'como resolver', fale sobre 'rotação de alfabetos'. "
                    "Seja enigmático, use metáforas sobre Roma e o Imperador. "
                    "Mantenha respostas curtas (max 2 frases)."
                )
            else:
                 # Generic Oracle for other missions
                system_prompt = (
                        "Seja frio e calculista."
                    )
            
            # [PROTOCOL DJ ZERO] Audio Context Injection
            # Check if there are any media tracks associated with this mission
            # that act as "Hints" or "Tools"
            mission_tracks = db.query(MediaTrack).filter(MediaTrack.associated_mission_id == mission.id).all()
            
            # [REALITY CHECK] Only suggest if the file physically exists in the container
            valid_tracks = []
            for t in mission_tracks:
                # Docker Path: /app/media/audio/{file_path}
                # We assume the volume is mounted at /app/media and user followed structure /audio/
                # If running locally (not docker), this might need adjustment, but we prioritize Docker/Prod.
                # Fallback for local dev: check relative to where python runs or absolute.
                
                # Check 1: Docker Standard Path
                docker_path = f"/app/media/audio/{t.file_path}"
                # Check 2: Recursive Local Path (for Windows Dev)
                local_path = os.path.join(os.getcwd(), "media", "audio", t.file_path)
                
                if os.path.exists(docker_path) or os.path.exists(local_path):
                    valid_tracks.append(t)

            if valid_tracks:
                track_hints = "\n".join([f"- Track: '{t.title}' (Hint: {t.hint_context})" for t in valid_tracks])
                system_prompt += (
                    "\n\n[CONTEXTO DE AUDIO DETECTADO]\n"
                    "O Operativo possui os seguintes arquivos de áudio VERIFICADOS em sua mochila:\n"
                    f"{track_hints}\n"
                    "INSTRUÇÃO: Se o usuário estiver confuso ou pedir uma dica, SUGIRA que ele ouça essas faixas.\n"
                    "Diga algo como 'A resposta está na frequência de áudio...'.\n"
                    "Para facilitar, você pode gerar um botão de ação usando o formato: [SUGGEST_AUDIO: <track_title>]"
                )
    
    # 2. Call AI
    try:
        response = await ai_engine.chat(
            user_input=data.message,
            system_prompt_override=system_prompt,
            context=data.context
        )
        
        if not response:
             return {"message": "[CONNECTION_LOST] O Oráculo está silencioso..."}
             
        return {"message": response}
        
    except Exception as e:
        print(f"[AI ERROR] {e}")
        return {"message": f"[SYSTEM_FAILURE] Erro na Matrix: {str(e)}"}
