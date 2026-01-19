import aiohttp
import asyncio
from backend.app.models import Operative

class CloudSync:
    """
    Serviço que roda em background. Pega os dados da Sessão Local (Raspberry)
    e envia para a API hospedada na Hostinger via Internet do Notebook (Gateway).
    Uses a simple in-memory queue for offline handling.
    """
    HOSTINGER_API = "https://nexus-global-rank.com/api/v1/ingest" # Placeholder
    API_KEY = "SECRET_NEXUS_KEY"
    
    _instance = None
    _queue = []

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(CloudSync, cls).__new__(cls)
        return cls._instance

    @classmethod
    async def sync_operative(cls, operative: Operative):
        payload = {
            "nickname": operative.nickname,
            "session_id": operative.id,
            "school_id": "CEEP_CASCAVEL_3DS", # Configurável
            "score": operative.global_score,
            "badges": operative.inventory,
            "alignment": operative.alignment.value
        }
        
        # Try to send immediately
        try:
            async with aiohttp.ClientSession() as session:
                # Simulating short timeout so we don't hang if offline
                async with session.post(
                    cls.HOSTINGER_API, 
                    json=payload, 
                    headers={"x-api-key": cls.API_KEY},
                    timeout=2.0
                ) as resp:
                    if resp.status == 200:
                        print(f"[CLOUD] Synced: {operative.nickname}")
                        return
                    else:
                        print(f"[CLOUD] Error {resp.status}: {operative.nickname}")
        except Exception as e:
            print(f"[CLOUD] Offline or Timeout. Queueing {operative.nickname}. Error: {e}")
            cls._queue.append(payload)

    @classmethod
    async def process_queue(cls):
        """Called periodically to retry failed syncs."""
        if not cls._queue:
            return
            
        pending = cls._queue[:]
        cls._queue = [] # Clear main queue, re-add failures needed
        
        async with aiohttp.ClientSession() as session:
            for payload in pending:
                try:
                    async with session.post(
                        cls.HOSTINGER_API, 
                        json=payload, 
                        headers={"x-api-key": cls.API_KEY},
                        timeout=2.0
                    ) as resp:
                        if resp.status == 200:
                             print(f"[CLOUD] Resynced: {payload['nickname']}")
                        else:
                             cls._queue.append(payload)
                except:
                    cls._queue.append(payload) # Still offline
