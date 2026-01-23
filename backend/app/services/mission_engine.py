import json
import os
from typing import Dict, Optional
from sqlalchemy.orm import attributes

from backend.app.models.operative import Operative
from backend.ai_core import NexusNPC, Persona

class NexusStoryEngine:
    _instance = None
    _missions_cache = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(NexusStoryEngine, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        self.missions_dir = "backend/app/data/missions"
        # Ensure directories exist
        if not os.path.exists(self.missions_dir):
            os.makedirs(self.missions_dir, exist_ok=True)

    def _load_mission(self, mission_id: str) -> Optional[Dict]:
        if mission_id in self._missions_cache:
            return self._missions_cache[mission_id]
        
        file_path = os.path.join(self.missions_dir, f"{mission_id}.json")
        if not os.path.exists(file_path):
            return None
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self._missions_cache[mission_id] = data
                return data
        except Exception as e:
            print(f"[StoryEngine] Error loading mission {mission_id}: {e}")
            return None

    async def get_current_text(self, operative: Operative, ai_client: NexusNPC = None) -> str:
        """Returns the text for the current state, optionally flavored by AI."""
        task_state = operative.current_task_state or {}
        mission_id = task_state.get("active_mission")
        
        if not mission_id:
            return "Nenhuma missão ativa. Use o comando 'missions' para escolher uma narrativa."
            
        mission_data = self._load_mission(mission_id)
        if not mission_data:
            return f"Erro: Missão '{mission_id}' não encontrada ou corrompida."
            
        current_node_id = operative.current_story_node or mission_data.get("initial_state")
        
        # Safety check if node exists
        node = mission_data.get("states", {}).get(current_node_id)
        if not node:
             return f"Erro Crítico: Nó '{current_node_id}' não existe na missão '{mission_id}'."
             
        base_text = node.get("text", "")
        
        # TODO: Implement AI Flavoring here later if desired
        return base_text

    async def process_input(self, operative: Operative, user_input: str, ai_client: NexusNPC) -> Dict:
        """
        Processes user input against the current node's valid transitions.
        Returns a Dict with 'lines': [str] and 'phase_update': str|None
        """
        task_state = operative.current_task_state or {}
        mission_id = task_state.get("active_mission")
        
        if not mission_id:
             return {"lines": ["Nenhuma missão ativa."], "phase_update": None}

        mission_data = self._load_mission(mission_id)
        if not mission_data:
             return {"lines": [f"Erro: Missão '{mission_id}' não encontrada."], "phase_update": None}
             
        current_node_id = operative.current_story_node or mission_data.get("initial_state")
        
        # Verify Node
        node = mission_data.get("states", {}).get(current_node_id)
        if not node:
             return {"lines": ["Erro de Sincronia: Nó de história inválido."], "phase_update": None}

        # Normalize Input
        clean_input = user_input.lower().strip()
        
        # --- LOGIC: FSM Transitions ---
        
        # 1. Check End Game
        if node.get("type") == "end_game":
            return {
                "lines": [node.get("text", "Missão Concluída.")], 
                "phase_update": "COMPLETE"
            }

        valid_inputs = node.get("valid_inputs", {})
        
        # 2. Check Valid Transition
        # We check if input is IN the keys
        # TODO: Support simplified matching or synonyms? For now exact match on key.
        
        next_node_id = valid_inputs.get(clean_input)
        
        if next_node_id:
            # TRANSITION!
            operative.current_story_node = next_node_id
            attributes.flag_modified(operative, "current_story_node")
            
            # Fetch Next Node Text
            next_node = mission_data.get("states", {}).get(next_node_id)
            base_text = next_node.get("text", "")
            
            # [AI FLAVOR TEXT]
            # If AI is active, we ask it to render this base_text
            final_text = base_text
            
            if operative.ai_mode and ai_client:
                # Prompt Engineering for the Storyteller
                context = {
                    "nickname": operative.nickname,
                    "mission": mission_data.get("title"),
                    "current_node": next_node_id
                }
                
                prompt = (
                    f"O usuário avançou na história. Estado atual: '{next_node_id}'.\n"
                    f"Texto Base (O QUE ACONTECEU): \"{base_text}\"\n"
                    f"Sua tarefa: Reescreva o 'Texto Base' como o personagem VICTORINO (Técnico Sarcástico) ou NEXUS (Sistema Frio), "
                    f"dependendo de quem está falando. Se for descrição, seja imersivo (Cyberpunk).\n"
                    f"Mantenha a informação chave intacta. Responda APENAS o texto narrado."
                )
                
                try:
                    # We use a lower latency call if possible, or just standard chat
                    # Using NexusNPC.chat logic
                    ai_response = await ai_client.chat(prompt, system_prompt_override="Você é o Narrador da Nexus Story Engine.")
                    if ai_response and len(ai_response) > 5:
                        final_text = ai_response
                except Exception as e:
                     print(f"[StoryEngine] AI Flavor Failed: {e}")
            
            # Check if this new node is an ENDING
            phase_update = None
            if next_node.get("type") == "end_game":
                 # Clear Active Mission or Mark as Done?
                 # ideally mark as done. For now just returning text.
                 # Maybe auto-advance to next mission?
                 next_mission = next_node.get("next_mission")
                 if next_mission:
                     # Auto-load next? Or just tell user?
                     # Let's keep it simple: Just user has to type 'missions' again.
                     operative.current_task_state = {} # Reset
                     attributes.flag_modified(operative, "current_task_state")
                     final_text += f"\n\n[MISSÃO CONCLUÍDA]. Próxima missão desbloqueada: {next_mission}"
            
            return {
                "lines": final_text.split('\n'),
                "phase_update": phase_update
            }
            
        else:
            # INVALID TRANSITION
            fallback = node.get("fallback_response", "Comando não reconhecido. Tente outra coisa.")
            return {
                "lines": [fallback],
                "phase_update": None
            }
