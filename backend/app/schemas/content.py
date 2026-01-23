from pydantic import BaseModel
from typing import List, Optional, Any

class TaskBase(BaseModel):
    id: str
    title: str
    order: int
    kill_chain_config: Optional[str] = None # JSON string

    class Config:
        from_attributes = True

class TaskRead(TaskBase):
    status: str = "LOCKED" # Computed field based on progress

class MissionRead(BaseModel):
    id: str
    title: str
    description: str
    required_level: str
    is_active: bool
    tasks: List[TaskRead] = []

    class Config:
        from_attributes = True

class TaskCreate(BaseModel):
    id: str
    title: str
    order: int
    kill_chain_config: Any # Flexible JSON

class MissionCreate(BaseModel):
    id: str
    title: str
    description: str
    required_level: str = "LAMMER"
    is_active: bool = True
    tasks: List[TaskCreate] = []
