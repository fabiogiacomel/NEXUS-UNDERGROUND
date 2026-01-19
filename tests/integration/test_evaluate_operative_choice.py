# tests/integration/test_evaluate_operative_choice.py

import pytest
import sys
import os
from uuid import uuid4

sys.path.append(os.getcwd())

from nexus.contexts.ethics.application.use_cases.evaluate_operative_choice import (
    EvaluateOperativeChoice,
    EvaluateOperativeChoiceInput,
)
from nexus.contexts.ethics.domain.services.moral_arbiter import MoralArbiter
from nexus.contexts.ethics.domain.ports.action_log_repository_port import ActionLogRepositoryPort

from nexus.contexts.core.domain.entities.operative import Operative
from nexus.contexts.core.domain.value_objects.nickname import Nickname
from nexus.contexts.core.domain.ports.repositories import OperativeRepositoryPort


class FakeOperativeRepo(OperativeRepositoryPort):
    def __init__(self):
        self.store = {}

    def find_by_id(self, operative_id):
        return self.store.get(operative_id)
        
    def get_by_hardware_id(self, hardware_id):
        return None # Not needed for this test

    def save(self, operative):
        self.store[operative.id] = operative


class FakeActionLogRepo(ActionLogRepositoryPort):
    def __init__(self):
        self.by_action_id = {}

    def get_by_action_id(self, action_id):
        return self.by_action_id.get(action_id)

    def save(self, log):
        self.by_action_id[log.action_id] = log


def test_evaluate_is_idempotent_and_does_not_double_apply_karma():
    operative_repo = FakeOperativeRepo()
    log_repo = FakeActionLogRepo()
    arbiter = MoralArbiter()

    op = Operative.recruit(nickname=Nickname("Neo"), hardware_id="AA:BB:CC:DD:EE:FF")
    operative_repo.save(op)

    uc = EvaluateOperativeChoice(
        arbiter=arbiter,
        operative_repo=operative_repo,
        action_log_repo=log_repo,
    )

    action_id = uuid4()

    out1 = uc.execute(
        EvaluateOperativeChoiceInput(
            action_id=action_id,
            operative_id=op.id,
            action_context="TASK_GENESIS_CHOICE",
            payload="HACKER",
            kind="CHOICE",
        )
    )

    karma_after_first = operative_repo.find_by_id(op.id).karma.value

    out2 = uc.execute(
        EvaluateOperativeChoiceInput(
            action_id=action_id,  # mesmo action_id -> idempotente
            operative_id=op.id,
            action_context="TASK_GENESIS_CHOICE",
            payload="HACKER",
            kind="CHOICE",
        )
    )

    karma_after_second = operative_repo.find_by_id(op.id).karma.value

    assert out1.verdict.judgment == out2.verdict.judgment
    assert karma_after_second == karma_after_first
    assert karma_after_first == 100 # Should trigger HACKER reward


def test_fail_closed_if_action_log_persistence_fails():
    class ExplodingLogRepo(FakeActionLogRepo):
        def save(self, log):
            raise RuntimeError("DB travou")

    operative_repo = FakeOperativeRepo()
    log_repo = ExplodingLogRepo()
    arbiter = MoralArbiter()

    op = Operative.recruit(nickname=Nickname("Trinity"), hardware_id="11:22:33:44:55:66")
    operative_repo.save(op)

    uc = EvaluateOperativeChoice(
        arbiter=arbiter,
        operative_repo=operative_repo,
        action_log_repo=log_repo,
    )

    before = operative_repo.find_by_id(op.id).karma.value

    with pytest.raises(RuntimeError):
        uc.execute(
            EvaluateOperativeChoiceInput(
                action_id=uuid4(),
                operative_id=op.id,
                action_context="TERMINAL_COMMAND",
                payload="rm -rf /", # Should trigger penalty if it worked
                kind="COMMAND",
            )
        )

    after = operative_repo.find_by_id(op.id).karma.value
    assert after == before  # Fail-Closed: sem log, sem efeito

def test_fail_closed_prevents_karma_change():
    # Setup com Repo que explode
    class BrokenLogRepo(FakeActionLogRepo):
        def save(self, log):
            raise IOError("Disk Full")

    op_repo = FakeOperativeRepo()
    op = Operative.recruit(Nickname("CrashTest"), "MAC:01")
    op_repo.save(op)
    
    uc = EvaluateOperativeChoice(
        arbiter=MoralArbiter(),
        operative_repo=op_repo,
        action_log_repo=BrokenLogRepo(),
    )

    before = op_repo.find_by_id(op.id).karma.value
    
    # Ação
    try:
        uc.execute(EvaluateOperativeChoiceInput(
            action_id=uuid4(),
            operative_id=op.id,
            action_context="TEST",
            payload="DESTRUCTIVE", # Deveria dar -50 karma
            kind="CHOICE"
        ))
    except IOError:
        pass # Erro esperado

    # Verificação: Karma deve estar intacto (0), não -50
    reloaded_op = op_repo.find_by_id(op.id)
    assert reloaded_op.karma.value == before
    print("\n[SUCCESS] Fail-Closed validado: Erro no log impediu alteração de Karma.")
