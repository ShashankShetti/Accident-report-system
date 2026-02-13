from fastapi import APIRouter, HTTPException, Query
from typing import List
from services.overpass import get_nearby_emergency_services

router = APIRouter()

@router.get("/", response_model=List[dict])
async def search_services(
    lat: float = Query(..., description="Latitude of the location"),
    lon: float = Query(..., description="Longitude of the location"),
    radius: int = Query(5000, description="Search radius in meters")
):
    services = await get_nearby_emergency_services(lat, lon, radius)
    if not services:
        return [] # Return empty list instead of 404 if simply no services found found
    return services
