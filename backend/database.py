from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime

# Database config
DATABASE_URL = "sqlite:///./nexus.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Models
class OperativeDB(Base):
    __tablename__ = "operatives"

    id = Column(String, primary_key=True, index=True) # UUID or SessionID
    nickname = Column(String, index=True)
    mac_address = Column(String, nullable=True)
    local_ip = Column(String, nullable=True)
    
    rank = Column(String, default="LAMMER")
    status = Column(String, default="CIVILIAN")
    
    karma_score = Column(Integer, default=0)
    global_score = Column(Integer, default=0)
    
    alignment = Column(String, default="NEUTRAL")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    logs = relationship("CommandLogDB", back_populates="operative")

class CommandLogDB(Base):
    __tablename__ = "command_logs"

    id = Column(Integer, primary_key=True, index=True)
    operative_id = Column(String, ForeignKey("operatives.id"))
    command_raw = Column(String)
    output_response = Column(String) # Serialized or truncated
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    operative = relationship("OperativeDB", back_populates="logs")

class MissionDB(Base):
    __tablename__ = "missions"

    id = Column(String, primary_key=True, index=True) # e.g., "op_genesis"
    title = Column(String)
    description = Column(String)
    required_level = Column(String, default="LAMMER")
    
    tasks = relationship("TaskDB", back_populates="mission")

class TaskDB(Base):
    __tablename__ = "tasks"

    id = Column(String, primary_key=True, index=True) # e.g., "task_00_1"
    mission_id = Column(String, ForeignKey("missions.id"))
    title = Column(String)
    sequence_order = Column(Integer)
    config_json = Column(String) # Stores the Kill Chain definition
    
    mission = relationship("MissionDB", back_populates="tasks")

def init_db():
    Base.metadata.create_all(bind=engine)
