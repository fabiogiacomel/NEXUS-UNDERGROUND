from backend.app.database import SessionLocal
from backend.app.models import MissionLog as CommandLogDB, Operative as OperativeDB
import sqlalchemy

def check():
    db = SessionLocal()
    try:
        ops = db.query(OperativeDB).all()
        logs = db.query(CommandLogDB).all()

        print(f"Operatives count: {len(ops)}")
        for op in ops:
            print(f" - {op.nickname} ({op.id})")

        print(f"Logs count: {len(logs)}")
        for log in logs:
            print(f"[{log.timestamp}] {log.command_raw} -> {log.output_response[:30]}...")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    check()
