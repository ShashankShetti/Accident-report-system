from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from models.incident import IncidentModel, IncidentUpdate
from models.user import UserModel
from database import get_database
from routers.auth import get_current_user
from routers.websockets import broadcast_alert
from bson import ObjectId

router = APIRouter()

@router.get("/", response_model=List[IncidentModel])
async def get_incidents():
    db = await get_database()
    incidents = await db["incidents"].find().to_list(1000)
    return incidents

@router.get("/{incident_id}", response_model=IncidentModel)
async def get_incident(incident_id: str):
    db = await get_database()
    incident = await db["incidents"].find_one({"_id": ObjectId(incident_id)})
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident

@router.put("/{incident_id}", response_model=IncidentModel)
async def update_incident(incident_id: str, incident_update: IncidentUpdate):
    db = await get_database()
    update_data = {k: v for k, v in incident_update.dict().items() if v is not None}
    
    if len(update_data) >= 1:
        update_result = await db["incidents"].update_one(
            {"_id": ObjectId(incident_id)}, {"$set": update_data}
        )
        if update_result.modified_count == 1:
            if (
                updated_incident := await db["incidents"].find_one({"_id": ObjectId(incident_id)})
            ) is not None:
                return updated_incident
    
    if (
        existing_incident := await db["incidents"].find_one({"_id": ObjectId(incident_id)})
    ) is not None:
        return existing_incident
        
    raise HTTPException(status_code=404, detail="Incident not found")

@router.post("/", response_model=IncidentModel)
async def create_incident(incident: IncidentModel):
    # This endpoint might be used by the system internally or manually by users
    db = await get_database()
    incident_dict = incident.dict(by_alias=True)
    # Remove _id if it's there to let Mongo generate it (or use the one provided)
    if "_id" in incident_dict and incident_dict["_id"] is None:
        del incident_dict["_id"]
        
    new_incident = await db["incidents"].insert_one(incident_dict)
    created_incident = await db["incidents"].find_one({"_id": new_incident.inserted_id})
    
    # Broadcast the new incident
    if created_incident:
        # Convert ObjectId to str for JSON serialization in broadcast
        alert_data = created_incident.copy()
        alert_data["_id"] = str(alert_data["_id"])
        if "id" in alert_data:
             alert_data["id"] = str(alert_data["id"])
        await broadcast_alert(alert_data)
        
    return created_incident
