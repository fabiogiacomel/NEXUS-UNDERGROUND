from sqlalchemy import Column, String, Integer, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from backend.app.database import Base

class Mission(Base):
    __tablename__ = "missions" # Ex: Operation Genesis
    
    id = Column(String, primary_key=True) # "op_genesis"
    title = Column(String)                # "Operação Gênesis"
    description = Column(String)
    is_active = Column(Boolean, default=False) # Se aparece no Dashboard
    required_level = Column(String, default="LAMMER") # NHS legacy support
    
    # [NEW] Twin Cores
    type = Column(String, default="MAIN") # MAIN, SIDE, REDEMPTION
    karma_impact = Column(Integer, default=0) # Reward/Penalty on completion
    
    tasks = relationship("Task", back_populates="mission")

class Task(Base):
    __tablename__ = "tasks" # Ex: Task 00 - Red Pill
    
    id = Column(String, primary_key=True) # "task_red_pill"
    mission_id = Column(String, ForeignKey("missions.id"))
    title = Column(String) # NHS support
    order = Column(Integer) # 1, 2, 3...
    
    # [NEW] Karma logic
    karma_impact = Column(Integer, default=0) 
    
    # O JSON da Kill Chain define os passos (Recon, Exploit)
    kill_chain_config = Column(JSON) 
    
    mission = relationship("Mission", back_populates="tasks")
