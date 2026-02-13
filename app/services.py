import httpx
from typing import Optional, Dict, Any, List
from fastapi import HTTPException


class ArtInstituteAPIService:
    """Service for interacting with Art Institute of Chicago API"""
    
    BASE_URL = "https://api.artic.edu/api/v1"
    
    async def validate_place_exists(self, external_id: str) -> bool:
        """
        Validate that a place (artwork) exists in the Art Institute API
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                # Try to fetch the artwork by ID
                response = await client.get(
                    f"{self.BASE_URL}/artworks/{external_id}",
                    params={"fields": "id,title"}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return "data" in data and data["data"] is not None
                return False
        except Exception:
            return False
    
    async def get_place_details(self, external_id: str) -> Optional[Dict[str, Any]]:
        """
        Get place details from Art Institute API
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/artworks/{external_id}",
                    params={"fields": "id,title,artist_title,date_display,image_id"}
                )
                
                if response.status_code == 200:
                    return response.json().get("data")
                return None
        except Exception:
            return None
    
    async def search_places(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search for places in the Art Institute API
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/artworks/search",
                    params={
                        "q": query,
                        "limit": limit,
                        "fields": "id,title,artist_title"
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data.get("data", [])
                return []
        except Exception:
            return []


# Cache for API responses (simple in-memory cache)
_place_cache: Dict[str, bool] = {}


async def validate_place_cached(external_id: str) -> bool:
    """
    Validate place with caching to reduce API calls
    """
    if external_id in _place_cache:
        return _place_cache[external_id]
    
    api_service = ArtInstituteAPIService()
    exists = await api_service.validate_place_exists(external_id)
    _place_cache[external_id] = exists
    return exists
