# nexus/contexts/core/domain/ports/repositories.py

from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from ..entities.operative import Operative


class OperativeRepositoryPort(ABC):
    """Interface (Port) para persistência de Operatives."""

    @abstractmethod
    def save(self, operative: Operative) -> None:
        """Persiste (cria ou atualiza) um Operative."""
        pass

    @abstractmethod
    def find_by_id(self, operative_id: UUID) -> Optional[Operative]:
        """Recupera por UUID."""
        pass

    @abstractmethod
    def get_by_hardware_id(self, hardware_id: str) -> Optional[Operative]:
        """Recupera por Hardware ID (Mac Address)."""
        pass
