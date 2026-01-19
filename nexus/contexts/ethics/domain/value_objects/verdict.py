# nexus/contexts/ethics/domain/value_objects/verdict.py

from dataclasses import dataclass
from enum import Enum

class JudgmentEnum(str, Enum):
    APPROVED = "APPROVED"       # Ação Hacker (White Hat)
    REJECTED = "REJECTED"       # Ação Cracker (Black Hat)
    NEUTRAL = "NEUTRAL"         # Ação Civil/Inócua

@dataclass(frozen=True, slots=True)
class Verdict:
    """VO imutável que representa a sentença do Arbiter."""
    judgment: JudgmentEnum
    karma_impact: int
    message: str

    @classmethod
    def punish(cls, severity: int, reason: str) -> "Verdict":
        # Fábrica semântica para punições
        return cls(JudgmentEnum.REJECTED, -abs(severity), reason)

    @classmethod
    def reward(cls, merit: int, reason: str) -> "Verdict":
        return cls(JudgmentEnum.APPROVED, abs(merit), reason)
