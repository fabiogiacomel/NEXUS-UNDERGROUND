import sys
import os

# Adjust path to find nexus/ and backend/
sys.path.append(os.getcwd())

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.database import Base # Use existing Base to create tables
from nexus.contexts.core.application.services import RecruitmentService
from nexus.infrastructure.persistence.sqlite.ops_adapter import SQLiteOperativeRepository

def run_test_harness():
    print("[HARNESS] Initializing In-Memory DB...")
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    print("[HARNESS] Wiring Dependencies...")
    repo = SQLiteOperativeRepository(session)
    service = RecruitmentService(repo)

    print("[HARNESS] Executing Use Case: Register Candidate...")
    op = service.register_candidate("Neo", "00:11:22:33:44:55")
    print(f"   > Operative Created: {op.nickname} [ID: {op.id}]")

    print("[HARNESS] Executing Use Case: Process Ethical Choice (RED PILL)...")
    result = service.process_ethical_choice(op.id, "HACKER")
    print(f"   > Result: {result}")
    
    # Verify persistence
    saved_op = repo.get_by_id(op.id)
    print(f"   > Verification: Saved Alignment = {saved_op.alignment.value}")
    
    assert saved_op.alignment.value == "HACKER"
    print("[HARNESS] Test PASSED ✅")

if __name__ == "__main__":
    run_test_harness()
