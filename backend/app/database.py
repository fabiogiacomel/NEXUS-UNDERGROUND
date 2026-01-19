import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# 1. Tenta pegar a URL do ambiente (Docker/Prod)
# 2. Se não existir, assume SQLite local (Debug/Windows)
DATABASE_URL = os.getenv("DATABASE_URL")
# raise Exception(f"DEBUG: ENV IS '{DATABASE_URL}'") # Uncomment to debug
print(f"[DEBUG] ENV DATABASE_URL: '{DATABASE_URL}'")

# [ROBUSTNESS] Ignore default Docker URL if running on Windows Host without Docker networking
if DATABASE_URL and "nexus_secure_pass" in DATABASE_URL and os.name == 'nt':
    print("[DEBUG] Ignoring Docker-Default DATABASE_URL on Windows Host -> Switching to SQLite.")
    DATABASE_URL = None

if not DATABASE_URL:
    # Caminho robusto para o nexus.db na raiz do projeto
    # Se rodar de 'backend/', sobe um nível. Se rodar da raiz, usa direto.
    # __file__ gives .../backend/app/database.py
    # dirname -> .../backend/app
    # dirname -> .../backend
    # dirname -> .../ (root)
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    db_path = os.path.join(base_dir, "nexus.db")
    DATABASE_URL = f"sqlite:///{db_path}"
    print(f"[DEBUG] Using Local SQLite: {DATABASE_URL}")

# Configuração específica para SQLite vs Postgres
connect_args = {}
if "sqlite" in DATABASE_URL:
    connect_args = {"check_same_thread": False}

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
    from backend.app.models import Operative, Mission, Task, MissionLog, Unit, StoryNode, StoryProgress, KarmaLog
    # Note: Ensure all models are imported so Alembic/SQLAlchemy knows about them
    # from backend.app.models.media import MediaTrack # (If this exists)
    try:
        from backend.app.models.media import MediaTrack
    except ImportError:
        pass # Handle case where media model might be moving or different
        
    print(f"[DEBUG] Metadata tables: {Base.metadata.tables.keys()}")
    Base.metadata.create_all(bind=engine)
