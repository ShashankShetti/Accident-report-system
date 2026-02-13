import httpx
import os
from typing import List, Dict

OVERPASS_URL = os.getenv("OVERPASS_URL", "https://overpass-api.de/api/interpreter")

async def get_nearby_emergency_services(lat: float, lon: float, radius: int = 5000) -> List[Dict]:
    """
    Fetch nearby hospitals and police stations using Overpass API.
    Args:
        lat: Latitude of the incident
        lon: Longitude of the incident
        radius: Search radius in meters (default 5000m)
    Returns:
        List of services with name, type, location, and distance (approx)
    """
    # Overpass QL query
    query = f"""
    [out:json];
    (
      node["amenity"="hospital"](around:{radius},{lat},{lon});
      way["amenity"="hospital"](around:{radius},{lat},{lon});
      relation["amenity"="hospital"](around:{radius},{lat},{lon});
      node["amenity"="police"](around:{radius},{lat},{lon});
      way["amenity"="police"](around:{radius},{lat},{lon});
      relation["amenity"="police"](around:{radius},{lat},{lon});
    );
    out center;
    """
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(OVERPASS_URL, data={"data": query}, timeout=30.0)
            response.raise_for_status()
            data = response.json()
            
            services = []
            for element in data.get("elements", []):
                service_type = element.get("tags", {}).get("amenity", "unknown")
                name = element.get("tags", {}).get("name", "Unknown")
                
                # For ways and relations, 'center' is provided by 'out center'
                location_lat = element.get("lat") or element.get("center", {}).get("lat")
                location_lon = element.get("lon") or element.get("center", {}).get("lon")
                
                if location_lat and location_lon:
                    services.append({
                        "id": element["id"],
                        "type": service_type,
                        "name": name,
                        "location": {
                            "latitude": location_lat,
                            "longitude": location_lon
                        },
                        # Simple distance calculation could be added here if needed
                    })
        return services
            
    except Exception as e:
        print(f"Error fetching emergency services: {e}")
        return []
