from backend.app.database import SessionLocal
from backend.app.models import Unit

db = SessionLocal()
units = db.query(Unit).all()

print(f"TOTAL UNITS: {len(units)}")
for u in units:
    print(f" - {u.callsign} (ID: {u.id}) [Code: {u.access_code}]")

db.close()
