# nexus/contexts/ethics/application/use_cases/evaluate_operative_choice.py

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal
from uuid import UUID

from nexus.contexts.ethics.domain.entities.action_log import ActionLog
from nexus.contexts.ethics.domain.ports.action_log_repository_port import ActionLogRepositoryPort
from nexus.contexts.ethics.domain.services.moral_arbiter import MoralArbiter
from nexus.contexts.ethics.domain.value_objects.verdict import Verdict, JudgmentEnum

from nexus.contexts.core.domain.ports.repositories import OperativeRepositoryPort


ChoiceKind = Literal["CHOICE", "COMMAND"]


@dataclass(frozen=True, slots=True)
class EvaluateOperativeChoiceInput:
    action_id: UUID
    operative_id: UUID
    action_context: str
    payload: str
    kind: ChoiceKind


@dataclass(frozen=True, slots=True)
class EvaluateOperativeChoiceOutput:
    verdict: Verdict
    new_karma_score: int


class EvaluateOperativeChoice:
    """
    Application Service (Ethics): integra Core + Ethics.
    Regras:
      - Idempotente por action_id (retorna cacheada)
      - Fail-Closed: se falhar log, não aplica karma
      - Persistência: log -> Operative
    """

    def __init__(
        self,
        *,
        arbiter: MoralArbiter,
        operative_repo: OperativeRepositoryPort,
        action_log_repo: ActionLogRepositoryPort,
    ) -> None:
        self._arbiter = arbiter
        self._operative_repo = operative_repo
        self._action_log_repo = action_log_repo

    def execute(self, inp: EvaluateOperativeChoiceInput) -> EvaluateOperativeChoiceOutput:
        # 1. Check de Idempotência (Cache Hit)
        existing_log = self._action_log_repo.get_by_action_id(inp.action_id)
        if existing_log:
            # Recupera o operative apenas para retornar o saldo atual
            op = self._operative_repo.find_by_id(inp.operative_id)
            current_score = op.karma.value if op else 0
            return EvaluateOperativeChoiceOutput(
                verdict=existing_log.verdict,
                new_karma_score=current_score
            )

        # 2. Carregar Agregado (Core)
        operative = self._operative_repo.find_by_id(inp.operative_id)
        if not operative:
            raise ValueError(f"Operative {inp.operative_id} not found.")

        # 3. Julgamento (Domain Service Puro)
        if inp.kind == "COMMAND":
            verdict = self._arbiter.judge_command(inp.payload)
        else:
            verdict = self._arbiter.judge_choice(inp.payload)

        # 4. Criação do Log (Entidade)
        log = ActionLog.record(
            action_id=inp.action_id,
            operative_id=inp.operative_id,
            context=inp.action_context,
            payload=inp.payload,
            verdict=verdict,
        )

        # 5. Persistência Crítica (Fail-Closed)
        # Se isso falhar, a exceção sobe e o código abaixo (update karma) nunca roda.
        self._action_log_repo.save(log)

        # 6. Atualização de Estado (Core)
        operative.apply_karma(verdict.karma_impact)
        self._operative_repo.save(operative)

        return EvaluateOperativeChoiceOutput(
            verdict=verdict,
            new_karma_score=operative.karma.value
        )
