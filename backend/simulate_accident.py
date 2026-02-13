import requests
import time
import random

API_URL = "http://localhost:8000/api/incidents"

def simulate_accident():
    # Simulate data
    accident_data = {
        "timestamp": "2023-10-27T10:30:00",
        "location": {
            "latitude": 12.9716,
            "longitude": 77.5946,
            "address": "MG Road, Bangalore"
        },
        "severity": "major",
        "description": "Vehicle collision detected by Camera #4",
        "status": "new",
        "video_url": "https://www.w3schools.com/html/mov_bbb.mp4" # Sample video
    }
    
    try:
        response = requests.post(API_URL, json=accident_data)
        if response.status_code == 200:
            print("Accident simulated successfully!")
            print("Response:", response.json())
        else:
            print("Failed to simulate accident:", response.text)
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    print("Simulating accident detection...")
    simulate_accident()
