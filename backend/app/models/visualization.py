from sqlalchemy import Column, String, Float, ForeignKey, JSON, Enum, Integer
from sqlalchemy.orm import relationship
from backend.app.database import Base

class StoryNode(Base):
    __tablename__ = "story_nodes"

    id = Column(String, primary_key=True) # "node_genesis_start"
    
    # Visual Position (Vue Flow)
    position_x = Column(Float, default=0.0)
    position_y = Column(Float, default=0.0)
    
    # Logic Link
    mission_id = Column(String, ForeignKey("missions.id"), nullable=True) 
    
    # REMOVED STATUS -> Moved to StoryProgress
    
    # Graph Edges (Adjacency List)
    connections = Column(JSON, default=list) 

    # Relationships
    mission = relationship("Mission")

class StoryProgress(Base):
    __tablename__ = "story_progress"
    
    id = Column(Integer, primary_key=True, index=True)
    unit_id = Column(String, ForeignKey("units.id"))
    node_id = Column(String, ForeignKey("story_nodes.id"))
    
    status = Column(String, default="LOCKED") # LOCKED, ACTIVE, COMPLETED
