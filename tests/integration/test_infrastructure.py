# tests/integration/test_infrastructure.py

import pytest
import sys
import os
from uuid import uuid4
from datetime import datetime

sys.path.append(os.getcwd())

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.database import Base
from backend.app.models import Operative as DBOperative
from backend.app.models import ActionLogDB

from nexus.contexts.core.domain.entities.operative import Operative, StatusEnum
from nexus.contexts.core.domain.value_objects.nickname import Nickname
from nexus.contexts.ethics.domain.entities.action_log import ActionLog
from nexus.contexts.ethics.domain.value_objects.verdict import Verdict, JudgmentEnum

from nexus.infrastructure.persistence.sqlite.operative_repository import SQLiteOperativeRepository
from nexus.infrastructure.persistence.sqlite.action_log_repository import SQLiteActionLogRepository

@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    return Session()

def test_operative_repository_persistence(db_session):
    repo = SQLiteOperativeRepository(db_session)
    
    # Create
    op = Operative.recruit(Nickname("Neo"), "AA:BB:CC:11:22:33")
    op.apply_karma(50)
    repo.save(op)
    
    # Retrieve
    retrieved = repo.find_by_id(op.id)
    assert retrieved is not None
    assert retrieved.id == op.id
    assert retrieved.nickname.value == "Neo"
    assert retrieved.karma.value == 50
    assert retrieved.hardware_id == "AA:BB:CC:11:22:33"

    # Update
    retrieved.promote()
    repo.save(retrieved)
    
    updated = repo.find_by_id(op.id)
    assert updated.status == StatusEnum.ELITE

def test_action_log_repository_persistence(db_session):
    repo = SQLiteActionLogRepository(db_session)
    
    log_id = uuid4()
    action_id = uuid4()
    op_id = uuid4()
    
    verdict = Verdict.reward(100, "Great Job")
    
    log = ActionLog.record(
        action_id=action_id,
        operative_id=op_id,
        context="TEST_CONTEXT",
        payload="TEST_PAYLOAD",
        verdict=verdict
    )
    
    # Persist
    repo.save(log)
    
    # Retrieve
    retrieved = repo.get_by_action_id(action_id)
    assert retrieved is not None
    assert retrieved.action_id == action_id
    assert retrieved.action_context == "TEST_CONTEXT"
    assert retrieved.verdict.karma_impact == 100
    assert retrieved.verdict.judgment == JudgmentEnum.APPROVED
    
    # Idempotency Check (Should be unique)
    from sqlalchemy.exc import IntegrityError
    
    # Try to insert duplicate action_id directly via DB (since Domain doesn't enforce Unique, Infra does)
    # Actually, the repo.save() wraps an insert/update. 
    # But ActionLog is immutable log, usually insert only.
    # The Model `ActionLogDB` has `unique=True` on `action_id`.
    
    duplicate_log = ActionLog.record(
        action_id=action_id, # SAME ID
        operative_id=op_id,
        context="RETRY",
        payload="PAYLOAD",
        verdict=verdict
    )
    
    with pytest.raises(IntegrityError):
        repo.save(duplicate_log)
