from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from backend.app.models import Operative

class MissionContext(ABC):
    """
    Abstract Base Class for all Nexus Missions (Contexts).
    Implements the State Pattern where each mission defines its own behavior.
    """

    def __init__(self, mission_id: str):
        self.mission_id = mission_id
        # State data specific to this runtime instance of the mission
        self.state_data: Dict[str, Any] = {}

    @abstractmethod
    async def process_command(self, cmd: str, operative: Operative, context_state: Dict) -> Dict:
        """
        Process a user command within the context of this mission.
        
        Args:
            cmd: The user's input string.
            operative: The User/Operative database model.
            context_state: A dictionary of persisted state for this mission (from DB).
            
        Returns:
            Dict containing 'lines' (list of strings) and optional 'phase_update'.
        """
        pass

    @abstractmethod
    def get_intro_text(self) -> List[str]:
        """Returns the initial text when this context is loaded."""
        pass

    def handle_global_commands(self, cmd: str, operative: Operative) -> Optional[Dict]:
        """
        Handles commands that are valid in ALL contexts (e.g., help, status).
        Returns a response Dict if handled, or None if the command is not global.
        """
        cmd_lower = cmd.lower().strip()

        # 1. Hive Status
        if cmd_lower == "hive status":
            # In a real implementation, this might query the Orchestrator
            return {"lines": ["Hive Status: ONLINE (Simulated)"], "phase_update": None}
        
        # 2. Clear Screen
        elif cmd_lower in ["cls", "clear", "limpar"]:
            return {"lines": ["__CLEAR_SIGNAL__"], "phase_update": None}
            
        # 3. PWD
        elif cmd_lower == "pwd":
            location = f"/ops/active/{self.mission_id}"
            return {"lines": [f"current_dir: {location}"], "phase_update": None}

        # 4. Global Help
        elif cmd_lower in ["help", "ajuda"]:
             return {
                "lines": [
                "[NEXUS GLOBAL PROTOCOL]",
                "> hive status : Check System Connection",
                "> status      : Operative Status",
                "> missions    : List available Histories",
                "> abort       : Exit current mission",
                "",
                f"[CURRENT CONTEXT: {self.mission_id}]",
                "Type mission-specific keywords."
                ],
                "phase_update": None
            }

        # 5. Status
        elif cmd_lower in ["status", "whoami"]:
             return {
                 "lines": [
                 f"OPERATIVE: {operative.nickname}",
                 f"GROUP: {operative.group_name}",
                 f"STATUS: {operative.status}",
                 f"LEVEL: {operative.level}"
                 ],
                 "phase_update": None
             }

        # 6. Abort/Exit
        elif cmd_lower in ["abort", "sair", "exit"]:
            return {
                "lines": ["*** MISSION ABORTED ***", "Returning to Root Shell..."],
                "phase_update": "ABORTED"
            }

        return None
