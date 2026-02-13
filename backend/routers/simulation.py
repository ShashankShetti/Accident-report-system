from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from typing import Optional, List
import shutil
import os
from datetime import datetime
from bson import ObjectId
import random
from geopy.geocoders import Nominatim
from models.incident import IncidentModel, Location
from database import get_database
from routers.websockets import broadcast_alert
from services.overpass import get_nearby_emergency_services
import cv2
import numpy as np
from PIL import Image
import io

router = APIRouter()

# Setup for managing uploaded images
UPLOAD_DIR = "static/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

geolocator = Nominatim(user_agent="accident_assist_demo")

def calculate_severity(image_path: str) -> tuple[str, int]:
    # Mock logic: In a real app, this would use the YOLO model result confidence and class
    # For demo, we randomize or use simple heuristics
    score = random.randint(40, 95)
    if score > 80:
        return "critical", score
    elif score > 60:
        return "major", score
    else:
        return "minor", score

async def process_alert_notifications(incident_data: dict, services: List[dict]):
    # Mock sending emails/SMS
    print(f"SENDING ALERTS FOR INCIDENT {incident_data.get('_id')}...")
    print(f"Notifying {len(services)} nearby services.")
    # Here you would integrate Twilio/SendGrid

@router.post("/", response_model=dict)
async def simulate_accident(
    background_tasks: BackgroundTasks,
    image: Optional[UploadFile] = File(None),
    lat: float = Form(...),
    lon: float = Form(...),
    camera_id: Optional[str] = Form(None)
):
    try:
        # 1. Handle Image
        filename = f"sim_{datetime.now().timestamp()}.jpg"
        file_path = os.path.join(UPLOAD_DIR, filename)
        
        if image:
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(image.file, buffer)
        else:
            # Create a dummy image if none provided (or handle error)
            img = Image.new('RGB', (640, 480), color = (73, 109, 137))
            img.save(file_path)

        # 2. Reverse Geocode
        try:
            location_info = geolocator.reverse((lat, lon))
            address = location_info.address if location_info else "Unknown Location"
        except Exception:
            address = "Location Service Unavailable"

        # 3. Severity Calculation
        severity_label, severity_score = calculate_severity(file_path)

        # 4. Find Nearby Services
        services = await get_nearby_emergency_services(lat, lon, radius=3000)
        # Sort by distance (mock, as overpass doesn't strictly sort by distance without post-processing)
        # For demo, we just take top 5
        nearby_services = services[:5]

        # 5. Create Incident
        incident_dict = {
            "timestamp": datetime.utcnow(),
            "location": {
                "latitude": lat,
                "longitude": lon,
                "address": address
            },
            "severity": severity_label,
            "description": f"Simulated accident detected at {address}. Severity Score: {severity_score}/100",
            "video_url": None, # Could be set if we processed video
            "snapshot_url": f"/static/uploads/{filename}",
            "status": "new",
            "reported_by": "simulation",
            "camera_id": camera_id,
            "severity_score": severity_score,
            "nearest_services": nearby_services,
            "alert_status": "sent"
        }

        db = await get_database()
        new_incident = await db["incidents"].insert_one(incident_dict)
        
        # Fetch back specifically to get ID and format
        created_incident = await db["incidents"].find_one({"_id": new_incident.inserted_id})
        
        # 6. Real-time Alert
        alert_payload = created_incident.copy()
        alert_payload["_id"] = str(alert_payload["_id"])
        alert_payload["id"] = alert_payload["_id"]
        # Convert datetime to str for JSON
        if isinstance(alert_payload.get("timestamp"), datetime):
            alert_payload["timestamp"] = alert_payload["timestamp"].isoformat()
            
        await broadcast_alert(alert_payload)

        # 7. Background Notifications
        background_tasks.add_task(process_alert_notifications, created_incident, nearby_services)

        return {
            "incident_id": str(new_incident.inserted_id),
            "severity_label": severity_label,
            "severity_score": severity_score,
            "address": address,
            "nearest_services": nearby_services,
            "alert_status": "sent",
            "snapshot_url": incident_dict["snapshot_url"]
        }

    except Exception as e:
        print(f"Simulation Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
