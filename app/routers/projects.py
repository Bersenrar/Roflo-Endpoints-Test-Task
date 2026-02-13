from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, List
from app.database import get_db
from app import models, schemas
from app.services import validate_place_cached, ArtInstituteAPIService

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.post("/", response_model=schemas.ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    project: schemas.ProjectCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new travel project with optional places.
    Places are validated against Art Institute API before being added.
    """
    # Validate places if provided
    if project.places:
        if len(project.places) > 10:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Maximum 10 places allowed per project"
            )
        
        # Validate each place exists in the API
        external_ids = [place.external_id for place in project.places]
        for external_id in external_ids:
            if not await validate_place_cached(external_id):
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Place with external_id '{external_id}' not found in Art Institute API"
                )
        
        # Check for duplicates
        if len(external_ids) != len(set(external_ids)):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Duplicate places are not allowed in the same project"
            )
    
    # Create project
    db_project = models.Project(
        name=project.name,
        description=project.description,
        start_date=project.start_date
    )
    db.add(db_project)
    db.flush()  # Get the project ID
    
    # Add places if provided
    if project.places:
        for place_data in project.places:
            db_place = models.Place(
                project_id=db_project.id,
                external_id=place_data.external_id,
                notes=place_data.notes,
                visited=place_data.visited
            )
            db.add(db_place)
    
    db.commit()
    db.refresh(db_project)
    
    return db_project


@router.get("/", response_model=List[schemas.ProjectListResponse])
def list_projects(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    is_completed: Optional[bool] = Query(None, description="Filter by completion status"),
    db: Session = Depends(get_db)
):
    """
    List all travel projects with pagination and optional filtering.
    """
    query = db.query(models.Project)
    
    if is_completed is not None:
        query = query.filter(models.Project.is_completed == is_completed)
    
    projects = query.offset(skip).limit(limit).all()
    
    # Add places_count to each project
    result = []
    for project in projects:
        places_count = len(project.places)
        project_dict = {
            "id": project.id,
            "name": project.name,
            "description": project.description,
            "start_date": project.start_date,
            "is_completed": project.is_completed,
            "created_at": project.created_at,
            "places_count": places_count
        }
        result.append(schemas.ProjectListResponse(**project_dict))
    
    return result


@router.get("/{project_id}", response_model=schemas.ProjectResponse)
def get_project(project_id: int, db: Session = Depends(get_db)):
    """
    Get a single travel project by ID.
    """
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with id {project_id} not found"
        )
    return project


@router.put("/{project_id}", response_model=schemas.ProjectResponse)
def update_project(
    project_id: int,
    project_update: schemas.ProjectUpdate,
    db: Session = Depends(get_db)
):
    """
    Update travel project information (name, description, start_date).
    """
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with id {project_id} not found"
        )
    
    update_data = project_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_project, field, value)
    
    db.commit()
    db.refresh(db_project)
    
    return db_project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: int, db: Session = Depends(get_db)):
    """
    Delete a travel project.
    A project cannot be deleted if any of its places are marked as visited.
    """
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with id {project_id} not found"
        )
    
    # Check if any place is visited
    visited_places = [place for place in db_project.places if place.visited]
    if visited_places:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete project with visited places"
        )
    
    db.delete(db_project)
    db.commit()
    
    return None
