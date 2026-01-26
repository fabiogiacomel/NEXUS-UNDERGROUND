import pytest
from unittest.mock import MagicMock
from backend.app.models import Operative
from backend.nexus.core.kernel import NexusKernel

@pytest.fixture
def mock_operative():
    """
    Creates a mock Operative for testing without DB.
    """
    op = MagicMock(spec=Operative)
    op.id = 1
    op.nickname = "TestUser"
    op.group_name = "testers"
    op.current_task_state = {}
    
    # Mock update_karma to do nothing
    op.update_karma = MagicMock()
    return op

@pytest.fixture
def kernel():
    """
    Returns a fresh NexusKernel instance.
    """
    # Force singleton reset if needed or just instantiate
    # Since NexusKernel is singleton, we might need to clear state
    k = NexusKernel()
    k.app_instances = {} # Clear running apps
    return k

@pytest.fixture
def session_state(mock_operative):
    return mock_operative.current_task_state

@pytest.fixture(autouse=True)
def mock_flag_modified(monkeypatch):
    """
    Mocks sqlalchemy.orm.attributes.flag_modified globally to prevent
    AttributeError: Mock object has no attribute '_sa_instance_state'
    when using Mock operatives.
    """
    mock = MagicMock()
    # Patch where it is imported in kernel.py (it's imported inside the function, so we must patch the source module)
    monkeypatch.setattr("sqlalchemy.orm.attributes.flag_modified", mock)
    return mock
