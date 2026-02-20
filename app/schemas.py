from pydantic import BaseModel
from datetime import datetime


class IncidentCreate(BaseModel):
    title: str
    description: str
    severity: str


class IncidentResponse(BaseModel):
    id: int
    title: str
    description: str
    severity: str
    created_at: datetime

    class Config:
        from_attributes = True