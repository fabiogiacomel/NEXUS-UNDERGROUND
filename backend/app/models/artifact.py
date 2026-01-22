from sqlalchemy import Column, String, Integer, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from backend.app.database import Base

class Artifact(Base):
    __tablename__ = "artifacts"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, index=True, nullable=False)
    author_id = Column(String, ForeignKey("operatives.id"), nullable=False)
    
    # Storage Paths (S3/Local)
    s3_key = Column(String, nullable=False) 
    cover_image_key = Column(String, nullable=True)
    
    # Metadata extracted from EPUB
    metadata_info = Column(JSON, default={})
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    author = relationship("Operative", backref="artifacts")
    personas = relationship("Persona", back_populates="artifact")
    
    def __repr__(self):
        return f"<Artifact {self.title}>"
