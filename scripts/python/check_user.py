from backend.app.database import SessionLocal
from backend.app.models import Operative, Unit

db = SessionLocal()
user = db.query(Operative).filter(Operative.nickname == 'fbia').first()
if user:
    print(f"✅ USER FOUND: {user.nickname}")
    print(f"   ID: {user.id}")
    print(f"   Status: {user.status}")
    print(f"   Karma: {user.karma_score}")
    print(f"   Unit ID: {user.unit_id}")
    
    if user.unit_id:
        unit = db.query(Unit).filter(Unit.id == user.unit_id).first()
        if unit:
            print(f"   Unit Name: {unit.callsign}")
else:
    print("❌ USER 'fbi' NOT FOUND in Database.")

db.close()
