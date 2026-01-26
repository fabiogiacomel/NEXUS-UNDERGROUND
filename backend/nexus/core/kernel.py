from typing import Dict, Optional, Type
from sqlalchemy.orm import Session
from backend.app.models import Operative
from backend.nexus.core.apps.base import NexusApp
from backend.nexus.core.apps.story_mode import StoryModeApp
from backend.nexus.core.apps.compiler import CompilerApp
import asyncio

# App Registry
INSTALLED_APPS: Dict[str, Type[NexusApp]] = {
    "nexus_stories": StoryModeApp,
    "gcc": CompilerApp
}

class NexusKernel:
    """
    Nexus OS v2.1 (Kernel + Shell)
    Acts as a Process Manager for Apps.
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(NexusKernel, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        
        # In a real OS, 'processes' table would map PID to App Instance.
        # Since we are essentially stateless HTTP, we need to re-hydrate the App Context per request
        # OR rely on Sticky Sessions/Memory.
        #
        # DECISION: For v2.1, we store the "Current App Name" in the Operative's DB Profile.
        # If `operative.current_app = "nexus_stories"`, we re-instantiate StoryModeApp and delegate.
        #
        # This requires adding 'current_app' column or using 'custom_data' JSON.
        # We will use 'current_task_state' JSON to store 'sys_active_app': 'nexus_stories'
        
        self.app_instances: Dict[str, NexusApp] = {} 
        # CACHE: Map operative_id -> AppInstance
        # WARNING: Memory leak risk if many users. Simple LRU or cleanup needed in prod.
        # For this prototype: Dictionary is fine.
        
        self._initialized = True

    async def input(self, cmd: str, operative: Operative, db: Session) -> Dict:
        """
        Shell Entry Point.
        """
        if not operative:
             return {"lines": ["KERNEL PANIC: Ghost User."]}

        # Load Session State
        # Load Session State
        if operative.current_task_state is None:
             operative.current_task_state = {}
        
        session_state = operative.current_task_state
        
        # 1. Determine Identity (whoami)
        clean_cmd = cmd.strip().lower()

        # 2. Check for Active App
        active_app_name = session_state.get("sys_active_app")
        
        active_app = None
        if active_app_name:
             # Retrieve or Re-hydrate App Instance
             # Ideally we cache instances in memory to keep their internal state alive (process memory)
             app_key = f"{operative.id}_{active_app_name}"
             
             if app_key in self.app_instances:
                 active_app = self.app_instances[app_key]
             else:
                 # Cold Boot of the App (Re-hydration)
                 if active_app_name in INSTALLED_APPS:
                     active_app = INSTALLED_APPS[active_app_name]() # New Instance
                     self.app_instances[app_key] = active_app
                 else:
                     # Error state: App Name in DB but not installed?
                     session_state.pop("sys_active_app")
                     active_app = None

        # 3. Process Logic
        response = None
        
        if active_app:
            # --- APP MODE ---
            # Special Kernel Override: Force exit from any app
            if cmd == "SIGKILL" or cmd == "force_quit":
                 active_app.on_exit(operative)
                 session_state.pop("sys_active_app", None)
                 self.app_instances.pop(f"{operative.id}_{active_app_name}", None)
                 return {"lines": [f"Process {active_app_name} Killed.", "Returned to Shell."]}

            # Delegate to App
            response = await active_app.process_input(cmd, operative, session_state)
            
            # Check for App Exit Signal
            if response.get("phase_update") == "APP_EXIT":
                 active_app.on_exit(operative)
                 session_state.pop("sys_active_app", None)
                 self.app_instances.pop(f"{operative.id}_{active_app_name}", None)
                 # Add exit message
                 response["lines"].append(f"[Process {active_app_name} Terminated]")
                 response["lines"].append("user@nexus:~$")

        else:
            # --- SHELL MODE (OS Commands) ---
            response = self._process_shell_commands(clean_cmd, operative, session_state)
            
        # 4. Persistence
        from sqlalchemy.orm.attributes import flag_modified
        flag_modified(operative, "current_task_state")
        flag_modified(operative, "xp")
        # DB Commit handled by caller (main.py)

        return response

    def _process_shell_commands(self, cmd: str, operative: Operative, session_state: Dict) -> Dict:
        """
        Native Shell Commands
        """
        clean_cmd = cmd.strip().lower()

        if clean_cmd in ["help", "ajuda", "?"]:
            return {
                "lines": [
                    "NEXUS OS v2.1 [amd64]",
                    "---------------------",
                    "INSTALLED APPLICATIONS:",
                    "  nexus_stories   - Narrative Engine & Simulations",
                    "  gcc             - C Compiler [NOT INSTALLED]",
                    "",
                    "SHELL COMMANDS:",
                    "  status, whoami  - User Info",
                    "  clear, cls      - Clear Terminal",
                    "  exit            - Logout"
                ],
                "phase_update": None
            }
            
        elif clean_cmd.replace("./", "") in INSTALLED_APPS:
             # LAUNCH APP (GENERIC)
             target_app_name = clean_cmd.replace("./", "")
             session_state["sys_active_app"] = target_app_name
             
             # Instantiate
             new_app = INSTALLED_APPS[target_app_name]()
             self.app_instances[f"{operative.id}_{target_app_name}"] = new_app
             
             # Start Protocol
             start_response = new_app.on_start(operative, session_state)
             
             return start_response

        # Global aliases
        elif clean_cmd in ["clear", "cls", "limpar"]:
             return {"lines": ["__CLEAR_SIGNAL__"], "phase_update": None}
             
        elif clean_cmd in ["whoami", "status"]:
             return {
                 "lines": [
                     f"USER: {operative.nickname}",
                     f"GID: {operative.group_name}",
                     f"HOME: /home/{operative.nickname}",
                     "SHELL: /bin/nexus_sh"
                 ],
                 "phase_update": None
             }
             
        elif clean_cmd == "exit":
             return {"lines": ["LOGOUT..."], "phase_update": "LOGOUT"}

        # Unknown
        return {
            "lines": [f"nexus_sh: command not found: {cmd}", "Type 'help' for valid commands."],
            "phase_update": None
        }
