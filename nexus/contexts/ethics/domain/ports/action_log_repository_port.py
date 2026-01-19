# nexus/contexts/ethics/domain/ports/action_log_repository_port.py

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from ..entities.action_log import ActionLog


class ActionLogRepositoryPort(ABC):
    @abstractmethod
    def get_by_action_id(self, action_id: UUID) -> Optional[ActionLog]:
        """Idempotência: retorna o log existente para o action_id, se houver."""
        pass

    @abstractmethod
    def save(self, log: ActionLog) -> None:
        pass
