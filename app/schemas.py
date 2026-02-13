from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import date, datetime


class PlaceBase(BaseModel):
    external_id: str = Field(..., description="External ID from Art Institute API")
    notes: Optional[str] = None
    visited: bool = False


class PlaceCreate(PlaceBase):
    pass


class PlaceUpdate(BaseModel):
    notes: Optional[str] = None
    visited: Optional[bool] = None


class PlaceResponse(PlaceBase):
    id: int
    project_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ProjectBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    start_date: Optional[date] = None


class ProjectCreate(ProjectBase):
    places: Optional[List[PlaceCreate]] = Field(default=[], max_length=10)

    @field_validator("places")
    @classmethod
    def validate_places(cls, v):
        if v and len(v) > 10:
            raise ValueError("Maximum 10 places allowed per project")
        return v


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    start_date: Optional[date] = None


class ProjectResponse(ProjectBase):
    id: int
    is_completed: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    places: List[PlaceResponse] = []

    class Config:
        from_attributes = True


class ProjectListResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    start_date: Optional[date] = None
    is_completed: bool
    created_at: datetime
    places_count: int

    class Config:
        from_attributes = True
