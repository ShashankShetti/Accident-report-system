from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from routers import auth, incidents, services, websockets, simulation
from database import connect_to_mongo, close_mongo_connection
import os

app = FastAPI(title="ML Accident Assist API")

# Mount static for images
os.makedirs("static/uploads", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Auth is optional/disabled for demo as per requirements
# app.include_router(auth.router, prefix="/api/auth", tags=["auth"]) 
app.include_router(incidents.router, prefix="/api/incidents", tags=["incidents"])
app.include_router(services.router, prefix="/api/services", tags=["services"])
app.include_router(websockets.router, tags=["websockets"])
app.include_router(simulation.router, prefix="/api/simulate", tags=["simulation"])

# CORS
origins = [
    "http://localhost:3000",
    "http://localhost:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_db_client():
    await connect_to_mongo()

@app.on_event("shutdown")
async def shutdown_db_client():
    await close_mongo_connection()

@app.get("/")
async def root():
    return {"message": "ML Accident Assist API is running"}
