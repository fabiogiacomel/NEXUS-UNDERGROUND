# nexus/contexts/core/application/use_cases/register_operative.py

from dataclasses import dataclass
from typing import Optional

from nexus.contexts.core.domain.entities.operative import Operative
from nexus.contexts.core.domain.value_objects.nickname import Nickname
from nexus.contexts.core.domain.ports.repositories import OperativeRepositoryPort


@dataclass
class RegisterOperativeInput:
    nickname: str
    mac_address: str


@dataclass
class RegisterOperativeOutput:
    operative: Operative
    is_new: bool
    message: str


class RegisterOperative:
    """Caso de Uso: Recrutamento de novo Operative."""

    def __init__(self, final_repo: OperativeRepositoryPort):
        self.repo = final_repo

    def execute(self, input_dto: RegisterOperativeInput) -> RegisterOperativeOutput:
        # 1. Idempotência: Verifica se hardware já existe
        existing = self.repo.get_by_hardware_id(input_dto.mac_address)
        if existing:
            return RegisterOperativeOutput(
                operative=existing,
                is_new=False,
                message=f"Operative {existing.nickname} recognized. Welcome back."
            )

        # 2. Fabricação de Value Object (Validação ocorre aqui)
        # Se falhar, lança DomainException que deve ser tratada pelo Controller/API
        nick_vo = Nickname(input_dto.nickname)

        # 3. Criação da Entidade
        new_op = Operative.recruit(nickname=nick_vo, hardware_id=input_dto.mac_address)

        # 4. Persistência
        self.repo.save(new_op)

        # 5. Retorno
        return RegisterOperativeOutput(
            operative=new_op,
            is_new=True,
            message=f"Welcome to Nexus, {new_op.nickname}."
        )
