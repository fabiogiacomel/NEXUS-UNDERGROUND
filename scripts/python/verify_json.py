from backend.app.database import SessionLocal
from backend.app.models import Task
import json

db = SessionLocal()
task = db.query(Task).filter(Task.id == "task_00_1").first()

if task and task.kill_chain_config:
    data = json.loads(task.kill_chain_config)
    print("✅ JSON INJECTION CONFIRMED")
    print(f"Phase: {data.get('phase')}")
    print(f"Intel: {data.get('intel', {}).get('situation')}")
    print(f"Vectors: {len(data.get('vectors', []))}")
else:
    print("❌ JSON DATA MISSING OR TASK NOT FOUND")

db.close()
