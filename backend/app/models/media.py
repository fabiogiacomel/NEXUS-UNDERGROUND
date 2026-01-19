from sqlalchemy import Column, Integer, String, Boolean
from backend.app.database import Base

class MediaTrack(Base):
    __tablename__ = "media_tracks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    genre = Column(String)
    hint_context = Column(String, nullable=True) # The "Secret" embedded in the song
    file_path = Column(String) # /media/audio/...
    associated_mission_id = Column(String, nullable=True, index=True) # [NEW] Link to Mission
    is_hidden = Column(Boolean, default=False)
