from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import projects, places

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Travel Planner API",
    description="A CRUD application for managing travel projects and places",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(projects.router)
app.include_router(places.router)


@app.get("/")
def root():
    return {
        "message": "Travel Planner API",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
