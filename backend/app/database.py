import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# 1. Tenta pegar a URL do ambiente (Docker/Prod)
# 2. Se não existir, assume SQLite local (Debug/Windows)
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    db_path = os.path.join(base_dir, "nexus.db")
    DATABASE_URL = f"sqlite:///{db_path}"
    print(f"[DEBUG] Local SQLite Fallback: {DATABASE_URL}")

connect_args = {}
if "sqlite" in DATABASE_URL:
    connect_args = {"check_same_thread": False}
else:
    # Postgres Optimizations could go here
    print(f"[DEBUG] Connecting to PostgreSQL: {DATABASE_URL}")

engine = create_engine(
    DATABASE_URL, 
    connect_args=connect_args
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    # Import models here to ensure they are registered with Base
    from backend.app.models import Operative, Mission, Task, MissionLog, Unit, StoryNode, StoryProgress, KarmaLog, Artifact, Persona, NeuralLog
    # Note: Ensure all models are imported so Alembic/SQLAlchemy knows about them
    # from backend.app.models.media import MediaTrack # (If this exists)
    try:
        from backend.app.models.media import MediaTrack
    except ImportError:
        pass # Handle case where media model might be moving or different
        
    print(f"[DEBUG] Metadata tables: {Base.metadata.tables.keys()}")
    Base.metadata.create_all(bind=engine)
