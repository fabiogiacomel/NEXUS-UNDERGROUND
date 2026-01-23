from sqlalchemy import Column, String, Integer, Enum, DateTime, JSON, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from enum import Enum as PyEnum
from backend.app.database import Base

class Alignment(str, PyEnum):
    NEUTRAL = "NEUTRAL"
    CHAOTIC = "CRACKER"   # Bloqueado/Penalizado
    LAWFUL = "HACKER"     # Acesso Root

class Role(str, PyEnum):
    OPERATIVE = "OPERATIVE" # Reader / Player
    CREATOR = "CREATOR"     # Author
    OVERSEER = "OVERSEER"   # Admin

class Operative(Base):
    __tablename__ = "operatives"

    # Identificação Única e Imutável
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    role = Column(String, default=Role.OPERATIVE.value) # [NEW] Identity Protocol
    group_name = Column(String, default="PLATEIA") # [NEW] User Group (Audience/Root/Etc)
    nickname = Column(String, unique=True, index=True)
    mac_address = Column(String, unique=True) # Fingerprint do dispositivo
    ip_address = Column(String, nullable=True) # Last known IP
    
    # Estado do Jogo
    level = Column(Integer, default=1) # Rank (1=Lammer, 2=Cracker, 3=Hacker)
    xp = Column(Integer, default=0)
    alignment = Column(String, default=Alignment.NEUTRAL.value)
    
    # [NEW] Twin Cores Architecture
    unit_id = Column(String, nullable=True) # Linked to Unit
    karma_score = Column(Integer, default=100)
    status = Column(String, default="ACTIVE") # ACTIVE, SHADOW_BANNED, REDEMPTION
    current_story_node = Column(String, nullable=True) # ID do StoryNode visual
    current_task_state = Column(JSON, default={}) # [BRAIN TRANSPLANT] Persistent Mission State
    
    # Telemetria
    created_at = Column(DateTime, default=datetime.utcnow)
    first_login = Column(DateTime, default=datetime.utcnow)
    
    # [NEW] AI Mode Control
    ai_mode = Column(Boolean, default=True) 

    # Relacionamentos
    logs = relationship("MissionLog", back_populates="operative")

    # --- Methods for Logic Compatibility ---
    def update_karma(self, amount: int):
        self.karma_score += amount
        if self.karma_score > 100: self.karma_score = 100
        if self.karma_score < 0: self.karma_score = 0
        
        # Auto-Status Update
        if self.karma_score < 30:
            self.status = "REDEMPTION"
            self.alignment = Alignment.CHAOTIC.value
        elif self.karma_score >= 50 and self.status == "REDEMPTION":
            self.status = "ACTIVE"
            self.alignment = Alignment.NEUTRAL.value
            
        # Standard Alignment Drift
        if self.karma_score >= 80:
            self.alignment = Alignment.LAWFUL.value
        elif self.karma_score <= 20:
            self.alignment = Alignment.CHAOTIC.value
        else:
             if self.status != "REDEMPTION":
                 self.alignment = Alignment.NEUTRAL.value
        
    @property
    def global_score(self):
        return self.xp
        
    @property
    def inventory(self):
        return [] # Placeholder logic

