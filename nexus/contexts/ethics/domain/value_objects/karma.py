# nexus/contexts/ethics/domain/value_objects/karma.py

from __future__ import annotations

from dataclasses import dataclass

from ..exceptions import EthicsDomainException


@dataclass(frozen=True, slots=True)
class Karma:
    value: int

    MIN = -100
    MAX = 100

    def __post_init__(self) -> None:
        if not isinstance(self.value, int):
            raise EthicsDomainException("Karma deve ser inteiro.")
        if self.value < self.MIN or self.value > self.MAX:
            raise EthicsDomainException(f"Karma fora do intervalo [{self.MIN}, {self.MAX}].")

    def apply(self, delta: int) -> "Karma":
        if not isinstance(delta, int):
            raise EthicsDomainException("Delta de karma deve ser inteiro.")
        new_val = self.value + delta
        if new_val < self.MIN:
            new_val = self.MIN
        if new_val > self.MAX:
            new_val = self.MAX
        return Karma(new_val)
