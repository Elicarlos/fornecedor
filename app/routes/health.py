from fastapi import APIRouter, status, Request
from fastapi.responses import JSONResponse
from app.core.config import get_settings

settings = get_settings()
router = APIRouter()

@router.get("/health")
async def health_check():
    all_systems_operational = True
    if all_systems_operational:
        return JSONResponse(content={"status": "healthy"}, status_code=status.HTTP_200_OK)
    
    else:
        return JSONResponse(content={"status": "unhealthy"}, status_code=status.HTTP_503_SERVICE_UNAVAILABLE)
    
@router.get("/info")
async def info(request: Request):
    return {
        "app_name": settings.app_name,
        "admin": settings.admin_email,
        
    }
