# tests/integration/test_register_operative.py

import pytest
import sys
import os

sys.path.append(os.getcwd())

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Import Domain & Infra
from backend.app.database import Base # Legacy Base to create tables
from nexus.contexts.core.application.use_cases.register_operative import RegisterOperative, RegisterOperativeInput
from nexus.infrastructure.persistence.sqlite.operative_repository import SQLiteOperativeRepository
from nexus.contexts.core.domain.exceptions import DomainException

@pytest.fixture
def in_memory_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine) # Creates 'operatives' table from legacy model definition
    Session = sessionmaker(bind=engine)
    return Session()

def test_register_new_operative(in_memory_session):
    # Prepare
    repo = SQLiteOperativeRepository(in_memory_session)
    use_case = RegisterOperative(repo)
    
    input_dto = RegisterOperativeInput(nickname="Neo", mac_address="AA:BB:CC:11:22:33")

    # Execute
    output = use_case.execute(input_dto)

    # Verify
    assert output.is_new is True
    assert output.operative.nickname.value == "Neo"
    assert str(output.operative.nickname) == "Neo"
    
    # Verify Persistence
    saved = repo.get_by_hardware_id("AA:BB:CC:11:22:33")
    assert saved is not None
    assert saved.id == output.operative.id

def test_register_existing_operative(in_memory_session):
    # Prepare
    repo = SQLiteOperativeRepository(in_memory_session)
    use_case = RegisterOperative(repo)
    
    # Register once
    use_case.execute(RegisterOperativeInput(nickname="Trinity", mac_address="11:11:11:11:11:11"))
    
    # Register again (Idempotency)
    output = use_case.execute(RegisterOperativeInput(nickname="TrinityClone", mac_address="11:11:11:11:11:11"))
    
    # Verify it returns existing, ignoring new nickname
    assert output.is_new is False
    assert output.operative.nickname.value == "Trinity" # Should keep original

def test_register_invalid_nickname(in_memory_session):
    repo = SQLiteOperativeRepository(in_memory_session)
    use_case = RegisterOperative(repo)
    
    # Should raise DomainException
    with pytest.raises(DomainException):
        use_case.execute(RegisterOperativeInput(nickname="Puta Vida", mac_address="00:00:00:00:00:00")) # "Puta" is in blacklist
        
    with pytest.raises(DomainException):
         use_case.execute(RegisterOperativeInput(nickname="", mac_address="00:00:00:00:00:00"))

