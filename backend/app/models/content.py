from sqlalchemy import Column, String, Integer, Boolean, ForeignKey, JSON, Table
from sqlalchemy.orm import relationship
from backend.app.database import Base

# Association Table for Many-to-Many
mission_tasks = Table(
    'mission_tasks',
    Base.metadata,
    Column('mission_id', String, ForeignKey('missions.id')),
    Column('task_id', String, ForeignKey('tasks.id'))
    # Optional: Column('order', Integer)
)

class Story(Base):
    __tablename__ = "stories"
    
    id = Column(String, primary_key=True) # "saga_awakening"
    title = Column(String)                # "The Awakening"
    description = Column(String)
    is_active = Column(Boolean, default=False)
    
    missions = relationship("Mission", back_populates="story")

class Mission(Base):
    __tablename__ = "missions" 
    
    id = Column(String, primary_key=True) # "op_genesis"
    story_id = Column(String, ForeignKey("stories.id"), nullable=True)
    
    title = Column(String)                
    description = Column(String)
    is_active = Column(Boolean, default=False) 
    required_level = Column(String, default="LAMMER") 
    
    type = Column(String, default="MAIN") 
    karma_impact = Column(Integer, default=0) 
    
    story = relationship("Story", back_populates="missions")
    tasks = relationship("Task", secondary=mission_tasks, back_populates="missions")

class Task(Base):
    __tablename__ = "tasks" 
    
    id = Column(String, primary_key=True) # "task_red_pill"
    # Removed direct mission_id
    
    title = Column(String) 
    order = Column(Integer, default=0) 
    
    karma_impact = Column(Integer, default=0) 
    kill_chain_config = Column(JSON) 
    
    missions = relationship("Mission", secondary=mission_tasks, back_populates="tasks")
