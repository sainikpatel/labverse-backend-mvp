from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ProjectCreate(BaseModel):
    title: str
    description: Optional[str] = None
    research_goal: Optional[str] = None


class ProjectResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    research_goal: Optional[str] = None
    created_at: Optional[datetime]

    model_config = {"from_attributes": True}
