from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from datetime import datetime
from backend.app.database import Base

class KarmaLog(Base):
    __tablename__ = "karma_logs"

    id = Column(Integer, primary_key=True, index=True)
    operative_id = Column(String, ForeignKey("operatives.id"))
    
    action_code = Column(String) # "FRIENDLY_FIRE", "ROOT_ACCESS", "HELP_OTHERS"
    karma_change = Column(Integer) # +10, -50
    description = Column(String) # "Tentou deletar banco de colega"
    
    timestamp = Column(DateTime, default=datetime.utcnow)
