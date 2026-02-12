from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.parkings import router as parkings_router
from app.users import router as users_router

app = FastAPI(title="Smart Parking System API")

# Routers
app.include_router(users_router)
app.include_router(parkings_router)

# CORS (for React frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # React frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Smart Parking System API is running 🚗"}