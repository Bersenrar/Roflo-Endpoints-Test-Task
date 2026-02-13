from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from app.database import get_db
from app import models, schemas
from app.services import validate_place_cached

router = APIRouter(prefix="/api/projects/{project_id}/places", tags=["places"])


@router.post("/", response_model=schemas.PlaceResponse, status_code=status.HTTP_201_CREATED)
async def add_place_to_project(
    project_id: int,
    place: schemas.PlaceCreate,
    db: Session = Depends(get_db)
):
    """
    Add a place to an existing project.
    The place must exist in the Art Institute API and not already be in the project.
    """
    # Check if project exists
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with id {project_id} not found"
        )
    
    # Check place limit
    places_count = len(db_project.places)
    if places_count >= 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum 10 places allowed per project"
        )
    
    # Check for duplicate place in project
    existing_place = db.query(models.Place).filter(
        models.Place.project_id == project_id,
        models.Place.external_id == place.external_id
    ).first()
    
    if existing_place:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Place with external_id '{place.external_id}' already exists in this project"
        )
    
    # Validate place exists in API
    if not await validate_place_cached(place.external_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Place with external_id '{place.external_id}' not found in Art Institute API"
        )
    
    # Create place
    db_place = models.Place(
        project_id=project_id,
        external_id=place.external_id,
        notes=place.notes,
        visited=place.visited
    )
    db.add(db_place)
    db.commit()
    db.refresh(db_place)
    
    # Refresh project to get updated places list
    db.refresh(db_project)
    # Update project completion status
    _update_project_completion_status(db_project, db)
    
    return db_place


@router.get("/", response_model=List[schemas.PlaceResponse])
def list_places(
    project_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    visited: Optional[bool] = Query(None, description="Filter by visited status"),
    db: Session = Depends(get_db)
):
    """
    List all places for a project with pagination and optional filtering.
    """
    # Check if project exists
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with id {project_id} not found"
        )
    
    query = db.query(models.Place).filter(models.Place.project_id == project_id)
    
    if visited is not None:
        query = query.filter(models.Place.visited == visited)
    
    places = query.offset(skip).limit(limit).all()
    return places


@router.get("/{place_id}", response_model=schemas.PlaceResponse)
def get_place(
    project_id: int,
    place_id: int,
    db: Session = Depends(get_db)
):
    """
    Get a single place within a project.
    """
    db_place = db.query(models.Place).filter(
        models.Place.id == place_id,
        models.Place.project_id == project_id
    ).first()
    
    if not db_place:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Place with id {place_id} not found in project {project_id}"
        )
    
    return db_place


@router.put("/{place_id}", response_model=schemas.PlaceResponse)
def update_place(
    project_id: int,
    place_id: int,
    place_update: schemas.PlaceUpdate,
    db: Session = Depends(get_db)
):
    """
    Update a place within a project (notes and/or visited status).
    """
    db_place = db.query(models.Place).filter(
        models.Place.id == place_id,
        models.Place.project_id == project_id
    ).first()
    
    if not db_place:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Place with id {place_id} not found in project {project_id}"
        )
    
    update_data = place_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_place, field, value)
    
    db.commit()
    db.refresh(db_place)
    
    # Update project completion status
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if db_project:
        # Refresh to get updated places
        db.refresh(db_project)
        _update_project_completion_status(db_project, db)
    
    return db_place


def _update_project_completion_status(project: models.Project, db: Session):
    """
    Helper function to update project completion status based on places visited status.
    """
    if not project.places:
        project.is_completed = False
    else:
        all_visited = all(place.visited for place in project.places)
        project.is_completed = all_visited
    
    db.commit()
