from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.orm import relationship
import uuid
from backend.app.database import Base

class Persona(Base):
    """
    The Soul of the Book.
    An NPC definition that dwells within an Artifact.
    """
    __tablename__ = "personas"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    artifact_id = Column(String, ForeignKey("artifacts.id"), nullable=False)
    
    name = Column(String, nullable=False)
    role_description = Column(String, nullable=True)
    
    # The Core Personality / System Prompt
    system_prompt = Column(String, nullable=False)
    
    # Voice Config (ElevenLabs / OpenAI)
    voice_id = Column(String, nullable=True)
    
    # Vector Database Reference
    vector_index_id = Column(String, nullable=True) # If we use separate collections per book

    # Relationship
    artifact = relationship("Artifact", back_populates="personas")

    def __repr__(self):
        return f"<Persona {self.name} of Artifact {self.artifact_id}>"
