# nexus/contexts/core/domain/entities/operative.py

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from uuid import UUID, uuid4

from ..value_objects.nickname import Nickname
from ..value_objects.karma_score import KarmaScore


class StatusEnum(str, Enum):
    ACTIVE = "ACTIVE"
    FROZEN = "FROZEN"
    ELITE = "ELITE"


@dataclass(slots=True)
class Operative:
    """Entidade do domínio: identidade + estado + comportamento."""
    id: UUID
    nickname: Nickname
    hardware_id: str
    status: StatusEnum = StatusEnum.ACTIVE
    karma: KarmaScore = field(default_factory=lambda: KarmaScore(0))

    @classmethod
    def recruit(cls, nickname: Nickname, hardware_id: str) -> "Operative":
        return cls(
            id=uuid4(),
            nickname=nickname,
            hardware_id=hardware_id,
            status=StatusEnum.ACTIVE,
            karma=KarmaScore(0)
        )

    def is_active(self) -> bool:
        return self.status == StatusEnum.ACTIVE or self.status == StatusEnum.ELITE

    def promote(self) -> None:
        if self.status == StatusEnum.FROZEN:
            return
        self.status = StatusEnum.ELITE

    def freeze(self) -> None:
        self.status = StatusEnum.FROZEN

    def apply_karma(self, delta: int) -> None:
        self.karma = self.karma.apply(delta)

