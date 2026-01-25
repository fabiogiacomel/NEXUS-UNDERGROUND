from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from backend.app.models import Operative

class NexusApp(ABC):
    """
    Abstract Base Class for all Nexus Applications.
    Apps are processes that take over the Terminal I/O.
    """

    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def on_start(self, operative: Operative, session_state: Dict) -> Dict:
        """
        Called when the Kernel launches this App.
        Return initial output lines.
        """
        pass

    @abstractmethod
    async def process_input(self, cmd: str, operative: Operative, session_state: Dict) -> Dict:
        """
        Process user input while this App is in focus.
        Returns standard response dict: {'lines': [], 'phase_update': ...}
        """
        pass

    @abstractmethod
    def on_exit(self, operative: Operative) -> Dict:
        """
        Called when the App is closed (either by user or internal logic).
        Perform cleanup here.
        """
        pass
