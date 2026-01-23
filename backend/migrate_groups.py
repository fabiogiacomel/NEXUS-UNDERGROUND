import sys
import os
from sqlalchemy import text

sys.path.append(os.getcwd())
from backend.app.database import SessionLocal

def migrate_groups():
    print("--- MIGRATING USER GROUPS ---")
    db = SessionLocal()
    try:
        # 1. Add Column if not exists
        print("[*] Checking for 'group_name' column...")
        try:
            db.execute(text("SELECT group_name FROM operatives LIMIT 1"))
            print("    Column 'group_name' already exists.")
        except Exception:
            print("    Column missing. Adding 'group_name'...")
            db.rollback() # Clear error
            db.execute(text("ALTER TABLE operatives ADD COLUMN group_name VARCHAR DEFAULT 'PLATEIA'"))
            db.commit()
            print("    [SUCCESS] Column added.")

        # 2. Update Defaults
        print("[*] Setting default group for existing users...")
        db.execute(text("UPDATE operatives SET group_name = 'PLATEIA' WHERE group_name IS NULL"))
        db.commit()
        
        # 3. Elevate Root
        print("[*] Elevating 'nexus_root'...")
        db.execute(text("UPDATE operatives SET group_name = 'ROOT' WHERE nickname = 'nexus_root'"))
        db.commit()
        
        print("[SUCCESS] Groups Migration Complete.")
        
    except Exception as e:
        print(f"[ERROR] Migration Failed: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    migrate_groups()
