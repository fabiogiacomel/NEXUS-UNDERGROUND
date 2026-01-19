# nexus/contexts/core/domain/value_objects/nickname.py

from __future__ import annotations

from dataclasses import dataclass
import re

from ..exceptions import DomainException


_NICK_MAX_LEN = 15

# Mantém pragmático: você vai evoluir isso depois (ex: lista externa/config, idioma, etc.)
_PROFANITY_BLACKLIST = {
    "porra",
    "caralho",
    "puta",
    "viado",
    "fdp",
    "pqp",
}

# Permite letras (incluindo acentos), números, underscore, hífen, ponto e espaço.
# Bloqueia caracteres típicos de injeção/XSS (<, >, ", ', ;, etc.)
_ALLOWED_PATTERN = re.compile(r"^[\w\-. áàâãäéèêëíìîïóòôõöúùûüçÇ]+$", re.IGNORECASE)


@dataclass(frozen=True, slots=True)
class Nickname:
    """Value Object imutável: representa um apelido validado do domínio."""
    value: str

    def __post_init__(self) -> None:
        raw = self.value

        if raw is None:
            raise DomainException("Nickname não pode ser None.")

        normalized = raw.strip()
        normalized = re.sub(r"\s+", " ", normalized)  # colapsa múltiplos espaços

        if not normalized:
            raise DomainException("Nickname não pode ser vazio.")

        if len(normalized) > _NICK_MAX_LEN:
            raise DomainException(f"Nickname excede {_NICK_MAX_LEN} caracteres.")

        # Bloqueio de caracteres suspeitos / fora do conjunto permitido
        if not _ALLOWED_PATTERN.match(normalized):
            raise DomainException("Nickname contém caracteres inválidos.")

        # Bloqueio simples de palavrões (case-insensitive, baseado em tokens)
        lowered_tokens = {t for t in re.split(r"\s+", normalized.lower()) if t}
        if lowered_tokens & _PROFANITY_BLACKLIST:
            raise DomainException("Nickname contém termos proibidos.")

        object.__setattr__(self, "value", normalized)

    def __str__(self) -> str:
        return self.value
