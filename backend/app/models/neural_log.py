from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from pgvector.sqlalchemy import Vector
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from backend.app.database import Base

class NeuralLog(Base):
    """
    Immortal Memory.
    Every interaction is stored with vector embeddings for long-term recall.
    """
    __tablename__ = "neural_logs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    
    operative_id = Column(String, ForeignKey("operatives.id"), nullable=False)
    persona_id = Column(String, ForeignKey("personas.id"), nullable=False)
    
    speaker = Column(String, nullable=False) # "OPERATIVE" or "PERSONA"
    message_content = Column(Text, nullable=False)
    
    # Vector Embedding for Semantic Search (Dimension 1536 for OpenAI ada-002)
    embedding = Column(Vector(1536))
    
    timestamp = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<NeuralLog {self.id} | {self.speaker}>"
