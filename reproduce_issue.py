import sys
import os

# Add project root to path
sys.path.append(os.getcwd())

from backend.app.database import init_db
from backend.seeder import seed_db
from backend.engine import NexusEngine # Trigger the crash

if __name__ == "__main__":
    print("Initializing DB...")
    init_db()
    print("Seeding DB...")
    seed_db()
    print("Checking Engine...")
    engine = NexusEngine()
    print("Done.")
