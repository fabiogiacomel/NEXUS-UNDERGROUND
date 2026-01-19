from backend.app.database import SessionLocal
from backend.app.models import Operative, Unit

db = SessionLocal()
# Get latest operative by creation time (assuming id is uuid, we rely on natural order or just list all)
# Actually, let's just list all to see the new one.
ops = db.query(Operative).all()

print(f"Total Operatives: {len(ops)}")
for op in ops:
    unit_name = "None"
    if op.unit_id:
        unit = db.query(Unit).filter(Unit.id == op.unit_id).first()
        if unit: unit_name = unit.callsign
        
    print(f"User: {op.nickname} | Unit: {unit_name} | Node: {op.current_story_node} | Status: {op.status}")

db.close()
