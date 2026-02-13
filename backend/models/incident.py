from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from bson import ObjectId
from models.user import PyObjectId

class Location(BaseModel):
    latitude: float
    longitude: float
    address: Optional[str] = None

class IncidentModel(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    location: Location
    severity: str  # e.g., "minor", "major", "critical"
    description: Optional[str] = None
    video_url: Optional[str] = None # Path to the recorded clip
    snapshot_url: Optional[str] = None # Path to the snapshot image
    status: str = "new"  # new, acknowledged, resolved
    reported_by: Optional[str] = "system" # system or user_id

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        schema_extra = {
            "example": {
                "timestamp": "2023-10-27T10:00:00",
                "location": {
                    "latitude": 37.7749,
                    "longitude": -122.4194,
                    "address": "123 Main St, San Francisco, CA"
                },
                "severity": "major",
                "description": "Two car collision identified",
                "status": "new"
            }
        }

class IncidentUpdate(BaseModel):
    status: Optional[str] = None
    description: Optional[str] = None
