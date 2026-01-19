# nexus/contexts/ethics/domain/entities/action_log.py

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4

from ..value_objects.verdict import Verdict


@dataclass(slots=True)
class ActionLog:
    id: UUID
    action_id: UUID          # Correlation ID
    operative_id: UUID
    action_context: str
    input_payload: str
    verdict: Verdict
    timestamp: datetime = field(default_factory=datetime.utcnow)

    @classmethod
    def record(
        cls,
        *,
        action_id: UUID,
        operative_id: UUID,
        context: str,
        payload: str,
        verdict: Verdict,
    ) -> "ActionLog":
        return cls(
            id=uuid4(),
            action_id=action_id,
            operative_id=operative_id,
            action_context=context,
            input_payload=payload,
            verdict=verdict,
        )
