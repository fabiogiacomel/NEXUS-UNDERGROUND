import json
import os
from typing import Dict, List, Any
from backend.app.models import Operative
from backend.nexus.core.missions.base import MissionContext
from sqlalchemy.orm.attributes import flag_modified

class Ep1BootMission(MissionContext):
    
    def __init__(self):
        super().__init__("ep1_boot")
        self.data = self._load_mission_data()
        
    def _load_mission_data(self) -> Dict:
        # Robust Logic with Pathlib
        try:
            from pathlib import Path
            
            # Base logic: Current file is in backend/nexus/core/missions/
            # JSON is in backend/app/data/missions/
            # We go up 4 levels to 'backend' root, then down to 'app/data/missions'
            
            current_file = Path(__file__).resolve()
            backend_root = current_file.parent.parent.parent.parent # nexus/core/missions -> core -> nexus -> backend -> ROOT (actually it's 4 levels up if inside backend/nexus/core/missions)
            # wait, backend/nexus/core/missions/ep1.py
            # parent = missions
            # parent.parent = core
            # parent.parent.parent = nexus
            # parent.parent.parent.parent = backend 
            
            # Let's try finding 'backend' directory anchor
            project_root = current_file
            while project_root.name != 'backend' and project_root.name != 'app': # Docker might mount at /app
                if project_root.parent == project_root: # Root of FS
                     break
                project_root = project_root.parent
            
            # If we hit 'backend' folder
            if project_root.name == 'backend':
                 json_path = project_root / 'app' / 'data' / 'missions' / 'ep1_boot.json'
            elif project_root.name == 'app': # Docker standard /app
                 json_path = project_root / 'backend' / 'app' / 'data' / 'missions' / 'ep1_boot.json'
            else:
                 # Last resort: Relative from CWD
                 json_path = Path("backend/app/data/missions/ep1_boot.json")

            if not json_path.exists():
                 # Debug fallback
                 print(f"[Ep1] Path not found: {json_path}")
                 # Try absolute if CWD is wrong
                 json_path = Path(r"c:\Users\fabio\Documents\NexusUndergroud\backend\app\data\missions\ep1_boot.json")

            if json_path.exists():
                with open(json_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"[Ep1] Loading Error: {e}")
            
        return {}

    def get_intro_text(self) -> List[str]:
        if not self.data:
            return ["ERROR: Mission Data Corrupted (ep1_boot.json not found)."]
        
        initial_node_id = self.data.get("initial_state", "start_node")
        node = self.data.get("states", {}).get(initial_node_id, {})
        return node.get("text", "").split('\n')

    async def process_command(self, cmd: str, operative: Operative, context_state: Dict) -> Dict:
        
        # 1. Check Global Commands First
        global_response = self.handle_global_commands(cmd, operative)
        if global_response:
             return global_response
             
        # 2. Local State Management
        # We store 'current_node' in the 'context_state' dict which is persisted by the Kernel/DB
        current_node_id = context_state.get("current_node", self.data.get("initial_state", "start_node"))
        
        node = self.data.get("states", {}).get(current_node_id)
        if not node:
            return {"lines": ["Error: Sync lost with Reality (Invalid Node)."], "phase_update": None}

        clean_input = cmd.lower().strip()
        
        # 3. Hidden Knowledge (Lore) Layer
        # Priority: Check if the user is asking about something in this context
        hidden_knowledge = node.get("hidden_knowledge", [])
        for secret in hidden_knowledge:
            keywords = [k for k in secret.get("keywords", []) if k and k.strip()]
            
            # Partial match: "tell me about boot" contains "boot"
            if any(k in clean_input for k in keywords):
                response_text = secret.get("response", "Segredo desbloqueado.")
                reward_xp = secret.get("reward_xp", 0)
                
                # Logic to give XP only once? For now, we just give it.
                # In refined versions, we check context_state['secrets_found'].
                
                if reward_xp > 0:
                     # We modify the operative directly here, assuming Kernel saves session
                     operative.xp += reward_xp
                     operative.update_karma(5)
                
                return {
                    "lines": response_text.split('\n') + [f"\n[SYSTEM] +{reward_xp} XP"],
                    "phase_update": None # Stay in current node
                }

        # 4. Valid Action (Transition) Layer
        valid_inputs = node.get("valid_inputs", {})
        
        # Check strict command match or "starts with" for arguments?
        # For this mission, inputs are simple keywords like "boot", "iniciar"
        next_node_id = valid_inputs.get(clean_input)
        
        if next_node_id:
            # TRANSITION
            next_node = self.data.get("states", {}).get(next_node_id)
            
            # update state
            context_state["current_node"] = next_node_id
            
            # Check End Game
            if next_node.get("type") == "end_game":
                 return {
                     "lines": next_node.get("text", "").split('\n'),
                     "phase_update": "COMPLETE"
                 }
            
            return {
                "lines": next_node.get("text", "").split('\n'),
                "phase_update": None # Just a state update, not a full phase change (unless end_game)
            }

        # 5. Invalid Command in this Context
        fallback = node.get("fallback_response", "Comando inválido neste contexto.")
        return {
            "lines": [fallback],
            "phase_update": None
        }
