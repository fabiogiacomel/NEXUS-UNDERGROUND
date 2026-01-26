from typing import Dict
from backend.app.models import Operative
from backend.nexus.core.apps.base import NexusApp
from backend.nexus.core.missions.ep1 import Ep1BootMission
from backend.nexus.core.missions.ep2 import Ep2CemeteryMission
# Import other missions as needed

class StoryModeApp(NexusApp):
    """
    The 'Game' Application. 
    Manages the Story Engine and individual Mission Contexts.
    """
    
    def __init__(self):
        super().__init__("StoryMode")
        self.active_mission_context = None

    def on_start(self, operative: Operative, session_state: Dict) -> Dict:
        # Check if user has an active mission in their session
        # 'current_task_state' in DB holds {'active_mission': 'ep1_boot', ...}
        
        task_state = operative.current_task_state or {}
        active_mission_id = task_state.get("active_mission")
        
        if active_mission_id == "ep1_boot":
            self.active_mission_context = Ep1BootMission()
        else:
            # If no active mission, do we show a menu? Or auto-start Ep1?
            # For this MVP, let's default to Ep1 if nothing set, OR show a "library"
            if not active_mission_id:
                # Auto-load EP1 for now as per previous logic, OR return a menu
                # Let's be cooler: Return a menu.
                return {
                    "lines": [
                        "NEXUS STORIES v2.0",
                        "------------------",
                        "Available Narratives:",
                        "[1] Protocolo de Inicialização (ep1_boot)",
                        "[2] Cemitério de Plataformas (ep2_cemetery)",
                        "",
                        "Type 'load ep1' or 'load ep2' to start."
                    ],
                    "phase_update": "APP_START"
                }
            else:
                 # Try to load others if registry needed
                 if active_mission_id == "ep1_boot":
                      self.active_mission_context = Ep1BootMission()
                 elif active_mission_id == "ep2_cemetery":
                      self.active_mission_context = Ep2CemeteryMission()
        
        if self.active_mission_context:
            intro = self.active_mission_context.get_intro_text()
            return {
                "lines": ["RESUMING NARRATIVE PROCESS..."] + intro,
                "phase_update": "MISSION_RESUME"
            }
            
        return {"lines": ["Select a Mission..."], "phase_update": None}

    async def process_input(self, cmd: str, operative: Operative, session_state: Dict) -> Dict:
        cmd_lower = cmd.lower().strip()
        
        # 1. App-Level Commands
        if cmd_lower in ["exit", "sair", "menu"]:
             # Signal to Kernel to close app? 
             # Or we return a special signal?
             # Implementation choice: return a "phase_update": "APP_EXIT" 
             # But Kernel needs to catch this.
             return {
                 "lines": ["Exiting Story Mode..."],
                 "phase_update": "APP_EXIT"
             }

        # 2. Mission Loading (Menu Logic)
        if not self.active_mission_context:
             if "load ep1" in cmd_lower or "boot" in cmd_lower: 
                  self.active_mission_context = Ep1BootMission()
                  session_state["active_mission"] = "ep1_boot"
                  
                  intro = self.active_mission_context.get_intro_text()
                  return {
                      "lines": ["LOADING EPISODE 1..."] + intro,
                      "phase_update": "MISSION_START"
                  }
             elif "load ep2" in cmd_lower:
                  self.active_mission_context = Ep2CemeteryMission()
                  session_state["active_mission"] = "ep2_cemetery"
                  
                  intro = self.active_mission_context.get_intro_text()
                  return {
                      "lines": ["LOADING EPISODE 2..."] + intro,
                      "phase_update": "MISSION_START"
                  }
             else:
                  return {"lines": ["Unknown command. Type 'load ep1', 'load ep2' or 'exit'."], "phase_update": None}

        # 3. Delegate to Mission Context
        # We pass the session_state direct
        response = await self.active_mission_context.process_command(cmd, operative, session_state)
        
        # Intercept Mission Exits
        if response.get("phase_update") == "ABORTED":
             self.active_mission_context = None
             session_state.pop("active_mission", None)
             return {
                 "lines": ["Mission Aborted. Returning to Story Menu.", "Type 'exit' to return to Shell."],
                 "phase_update": "MISSION_END"
             }
             
        if response.get("phase_update") == "COMPLETE":
             # Handle completion
             self.active_mission_context = None
             session_state.pop("active_mission", None)
             # Maybe auto-unlock next?
             return {
                 "lines": response["lines"] + ["", "Episode Complete. returning to Menu."],
                 "phase_update": "MISSION_COMPLETE"
             }

        return response

    def on_exit(self, operative: Operative) -> Dict:
         return {"lines": ["Story Mode Process Terminated."]}
