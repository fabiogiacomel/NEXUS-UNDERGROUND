# nexus/contexts/core/domain/value_objects/karma_score.py

from __future__ import annotations

from dataclasses import dataclass

from ..exceptions import DomainException


@dataclass(frozen=True, slots=True)
class KarmaScore:
    value: int

    MIN = -100
    MAX = 100

    def __post_init__(self) -> None:
        if not isinstance(self.value, int):
            raise DomainException("KarmaScore deve ser inteiro.")
        if self.value < self.MIN or self.value > self.MAX:
            raise DomainException(f"KarmaScore fora do intervalo [{self.MIN}, {self.MAX}].")

    def apply(self, delta: int) -> "KarmaScore":
        if not isinstance(delta, int):
            raise DomainException("Delta deve ser inteiro.")
        new_val = self.value + delta
        if new_val < self.MIN:
            new_val = self.MIN
        if new_val > self.MAX:
            new_val = self.MAX
        return KarmaScore(new_val)
