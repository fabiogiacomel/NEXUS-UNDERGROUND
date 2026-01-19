from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.app.database import Base

class MissionLog(Base):
    __tablename__ = "mission_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    operative_id = Column(String, ForeignKey("operatives.id"))
    task_id = Column(String, ForeignKey("tasks.id"), nullable=True) # Nullable because some actions might be general
    
    action = Column(String)  # "CMD_EXEC", "ETHICAL_CHOICE", "FLAG_SUBMIT"
    payload = Column(String) # O comando exato ou a escolha feita
    result = Column(String)  # "SUCCESS", "FAIL", "KICKED"
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    operative = relationship("Operative", back_populates="logs")
