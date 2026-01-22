import sqlite3
import os

# Target the DB created by the running service
db_path = "backend/nexus.db"

if not os.path.exists(db_path):
    print(f"ERROR: {db_path} not found.")
    exit(1)

conn = sqlite3.connect(db_path)
c = conn.cursor()

try:
    print("--- OPERATIVES ---")
    for row in c.execute('SELECT id, nickname, alignment FROM operatives'):
        print(row)

    print("\n--- MISSIONS ---")
    for row in c.execute('SELECT id, title, required_level FROM missions'):
        print(row)
        
    print("\n--- TASKS ---")
    for row in c.execute('SELECT id, mission_id, title, "order" FROM tasks ORDER BY "order"'):
        print(row)
        
except Exception as e:
    print(f"QUERY ERROR: {e}")

conn.close()
