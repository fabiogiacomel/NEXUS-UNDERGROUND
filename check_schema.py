from sqlalchemy import create_engine, inspect
from backend.app.database import engine, SessionLocal
from backend.app.models import Unit

inspector = inspect(engine)
tables = inspector.get_table_names()
print(f"Tables: {tables}")

if "units" in tables:
    db = SessionLocal()
    units = db.query(Unit).all()
    print(f"Units Count: {len(units)}")
    for u in units:
        print(f" - {u.callsign} ({u.id})")
    db.close()
else:
    print("❌ TABLE 'units' MISSING!")
