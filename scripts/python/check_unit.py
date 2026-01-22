from backend.app.database import SessionLocal
from backend.app.models import Unit

db = SessionLocal()
unit = db.query(Unit).filter(Unit.callsign == "teste").first()

if unit:
    print(f"✅ UNIT FOUND: {unit.callsign} (ID: {unit.id}) [Code: {unit.access_code}]")
else:
    print("❌ UNIT NOT FOUND")

db.close()
