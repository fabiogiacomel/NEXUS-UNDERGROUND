import os
import sys
from sqlalchemy import create_engine, select, text, inspect
from sqlalchemy.orm import sessionmaker

# Ensure we can import app code
sys.path.append(os.getcwd())
sys.path.append(os.path.dirname(os.getcwd()))

from app.database import Base, DATABASE_URL as ENV_DB_URL
from app.models import *

# Configuration
# Source: Local SQLite
base_dir = os.path.dirname(os.path.abspath(__file__))
# Navigate up if we are in backend/
if base_dir.endswith("backend"):
    root_dir = os.path.dirname(base_dir) # Documents/NexusUnderground
else:
    root_dir = base_dir

SQLITE_PATH = os.path.join(root_dir, "nexus.db")
# Force forward slashes for SQLAlchemy URL
# On Windows: sqlite:///C:/path/to/db
SQLITE_PATH_FWD = SQLITE_PATH.replace("\\", "/")
SOURCE_URL = f"sqlite:///{SQLITE_PATH_FWD}"

# Target: PostgreSQL
# We assume we are running this from the host machine, so we use localhost instead of 'db' container name
# Check if ENV_DB_URL is set to a container URL (contains @db or @nexus_core_db)
TARGET_URL = ENV_DB_URL
if TARGET_URL and ("@db" in TARGET_URL or "@nexus_core_db" in TARGET_URL):
    print(f"[INFO] Detected container URL: {TARGET_URL}")
    print("[INFO] Switching to 'localhost' for host-based migration...")
    TARGET_URL = TARGET_URL.replace("@db", "@localhost").replace("@nexus_core_db", "@localhost")

if not TARGET_URL:
    # Default fallback matching docker-compose
    TARGET_URL = "postgresql://nexus:nexus_secure_pass@localhost:5432/nexus_ops"

print(f"Source: {SOURCE_URL}")
print(f"Target: {TARGET_URL}")

def migrate():
    # 1. Connect to Source
    if not os.path.exists(SQLITE_PATH):
        print(f"[ERROR] Source database not found at {SQLITE_PATH}")
        return

    source_engine = create_engine(SOURCE_URL)
    
    try:
        insp = inspect(source_engine)
        print(f"[DEBUG] Source Tables Found: {insp.get_table_names()}")
    except Exception as e:
        print(f"[ERROR] Inspecting source failed: {e}")
    
    # 2. Connect to Target
    try:
        target_engine = create_engine(TARGET_URL)
        with target_engine.connect() as conn:
            pass
    except Exception as e:
        print(f"[ERROR] Could not connect to target database: {e}")
        print("Ensure Docker is running: docker-compose up -d db")
        return

    # 3. Get Tables in Dependency Order
    # sorted_tables gives us the order to INSERT (parents first)
    tables = Base.metadata.sorted_tables
    
    with source_engine.connect() as source_conn, target_engine.connect() as target_conn:
        # Disable FK checks on target for bulk operations? 
        # Actually better to just delete in reverse order and insert in correct order.
        
        print("\n--- Cleaning Target Database ---")
        # Reverse order for deletion
        for table in reversed(tables):
            print(f"Truncating {table.name}...")
            # CASCADE might be needed for Postgres, but if we delete children first it should be fine.
            # Using TRUNCATE CASCADE is safer/faster on Postgres.
            try:
                target_conn.execute(text(f"TRUNCATE TABLE {table.name} CASCADE;"))
                target_conn.commit()
            except Exception as e:
                print(f"Warning truncating {table.name}: {e}")
                target_conn.rollback()

        print("\n--- Migrating Data ---")
        inspector = inspect(source_engine)
        
        for table in tables:
            print(f"Migrating {table.name}...")
            
            # check which columns actually exist in source sqlite
            try:
                source_columns = [c['name'] for c in inspector.get_columns(table.name)]
            except Exception:
                # Table might not exist in source?
                print(f"[WARN] Table {table.name} not found in source schema inspection.")
                continue

            # Filter table.c to only those that exist
            cols_to_select = [c for c in table.c if c.name in source_columns]
            
            if not cols_to_select:
                print(f"[WARN] No matching columns found for {table.name}. Skipping.")
                continue
                
            # Read from Source using specific columns
            rows = source_conn.execute(select(*cols_to_select)).all()
            count = len(rows)
            print(f"Found {count} rows in source.")
            
            if count > 0:
                # Prepare data with defaults
                data = []
                for row in rows:
                    row_dict = row._asdict()
                    
                    # Fill missing columns with defaults
                    for col in table.c:
                        if col.name not in row_dict:
                            # Use default if available
                            if col.default is not None:
                                arg = col.default.arg
                                if callable(arg):
                                    row_dict[col.name] = arg(None) # Context is usually passed? Or just arg()
                                    # SQLAlchemy defaults often take context. Simple lambdas don't.
                                    # Safe bet for simple defaults: try arg() or checks.
                                    # For this project, uuid and strings are expected.
                                    try: 
                                        row_dict[col.name] = arg(None) 
                                    except:
                                        try:
                                            row_dict[col.name] = arg()
                                        except:
                                            row_dict[col.name] = None
                                else:
                                    row_dict[col.name] = arg
                            elif col.nullable:
                                row_dict[col.name] = None
                            else:
                                # Critical failure if we can't fill non-nullable
                                print(f"[WARN] Column {col.name} missing and no default!")
                    
                    data.append(row_dict)

                # Insert into Target
                try:
                    target_conn.execute(table.insert(), data)
                    target_conn.commit()
                    print(f"Successfully inserted {count} rows.")
                except Exception as e:
                    print(f"Failed to insert data for {table.name}: {e}")
                    target_conn.rollback()
            else:
                print("Skipping (empty).")

    print("\n[SUCCESS] Migration completed.")

if __name__ == "__main__":
    confirmation = input("This will OVERWRITE the target PostgreSQL database. Type 'YES' to proceed: ")
    if confirmation.strip() == "YES":
        migrate()
    else:
        print("Migration cancelled.")
