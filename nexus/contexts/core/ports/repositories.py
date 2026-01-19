from abc import ABC, abstractmethod
from typing import List, Optional
from ..domain.entities import Operative, Mission

class OperativeRepository(ABC):
    @abstractmethod
    def save(self, operative: Operative) -> Operative:
        pass
    
    @abstractmethod
    def get_by_id(self, oid: str) -> Optional[Operative]:
        pass
        
    @abstractmethod
    def get_by_mac(self, mac: str) -> Optional[Operative]:
        pass

class MissionRepository(ABC):
    @abstractmethod
    def list_active(self) -> List[Mission]:
        pass
    
    @abstractmethod
    def get_by_id(self, mid: str) -> Optional[Mission]:
        pass
