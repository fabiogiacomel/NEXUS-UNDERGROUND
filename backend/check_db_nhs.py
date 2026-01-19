from backend.database import SessionLocal, MissionDB, TaskDB

def check_nhs():
    db = SessionLocal()
    try:
        missions = db.query(MissionDB).all()
        print(f"Missions Found: {len(missions)}")
        for m in missions:
            print(f"[{m.id}] {m.title}")
            tasks = db.query(TaskDB).filter_by(mission_id=m.id).order_by(TaskDB.sequence_order).all()
            for t in tasks:
                 print(f"  - ({t.sequence_order}) {t.title} [ID: {t.id}]")
    finally:
        db.close()

if __name__ == "__main__":
    check_nhs()
