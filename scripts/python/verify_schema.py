import sys
import os

# Add project root to path
sys.path.append(os.getcwd())

try:
    from backend.app.database import init_db, engine
    from backend.app.models import Operative, Artifact, Persona, NeuralLog, Role, Base
    
    print("Imports successful.")
    
    # Print table names that would be created
    print("Tables to be created:", Base.metadata.tables.keys())
    
    # Dry run of table creation (won't actually work without DB connection if strict, but let's see)
    # init_db() 
    print("Schema definition confirmed.")

except Exception as e:
    print(f"FAILED: {e}")
    import traceback
    traceback.print_exc()
