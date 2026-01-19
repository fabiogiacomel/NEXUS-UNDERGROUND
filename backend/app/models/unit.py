from sqlalchemy import Column, String, DateTime
from datetime import datetime
import uuid
from backend.app.database import Base

class Unit(Base):
    __tablename__ = "units"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    callsign = Column(String, unique=True) # e.g. "Alpha-2026"
    access_code = Column(String, unique=True, index=True) # e.g. "NEXUS-A"
    created_at = Column(DateTime, default=datetime.utcnow)
