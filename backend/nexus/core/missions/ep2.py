import json
from pathlib import Path
from typing import Dict, List
from backend.app.models import Operative
from backend.nexus.core.missions.base import MissionContext

class Ep2CemeteryMission(MissionContext):
    def __init__(self):
        super().__init__("ep2_cemetery")
        self.data = self._load_mission_data()
        
    def _load_mission_data(self) -> Dict:
        # Reusing robust loading logic from Ep1 or simplified
        try:
            # Flexible path finding
            current_file = Path(__file__).resolve()
            project_root = current_file
            while project_root.name != 'backend' and project_root.name != 'app':
                if project_root.parent == project_root:
                    break
                project_root = project_root.parent
            
            if project_root.name == 'backend':
                 json_path = project_root / 'app' / 'data' / 'missions' / 'ep2_cemetery.json'
            else:
                 json_path = sorted(Path(".").rglob("ep2_cemetery.json"))[0]

            if json_path and json_path.exists():
                with open(json_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"[Ep2] Loading Error: {e}")
            
        return {}

    def get_intro_text(self) -> List[str]:
        if not self.data:
            return ["ERROR: Mission Data Corrupted (ep2_cemetery.json not found)."]
        
        initial_node_id = self.data.get("initial_state", "start_node")
        node = self.data.get("states", {}).get(initial_node_id, {})
        return node.get("text", "").split('\n')

    async def process_command(self, cmd: str, operative: Operative, context_state: Dict) -> Dict:
        # Logic is identical to Ep1 for now, but separated for future custom mechanics
        
        global_response = self.handle_global_commands(cmd, operative)
        if global_response: return global_response
             
        current_node_id = context_state.get("current_node", self.data.get("initial_state", "start_node"))
        node = self.data.get("states", {}).get(current_node_id)
        if not node: return {"lines": ["Error: Sync lost."], "phase_update": None}

        clean_input = cmd.lower().strip()
        
        # Lore Check
        hidden_knowledge = node.get("hidden_knowledge", [])
        for secret in hidden_knowledge:
            keywords = secret.get("keywords", [])
            if any(k in clean_input for k in keywords):
                return {
                    "lines": secret.get("response", "").split('\n') + [f"\n[SYSTEM] +{secret.get('reward_xp', 0)} XP"],
                    "phase_update": None
                }

        # Action Check
        valid_inputs = node.get("valid_inputs", {})
        # Special case: check if input is exactly the key (case insensitive)
        next_node_id = valid_inputs.get(clean_input)
        
        if next_node_id:
            next_node = self.data.get("states", {}).get(next_node_id)
            context_state["current_node"] = next_node_id
            
            phase = "COMPLETE" if next_node.get("type") == "end_game" else None
            return {
                "lines": next_node.get("text", "").split('\n'),
                "phase_update": phase
            }

        return {
            "lines": [node.get("fallback_response", "Comando inválido.")],
            "phase_update": None
        }
