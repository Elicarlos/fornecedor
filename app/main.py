from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.routes import health
from app.core.limiter import limiter
from slowapi import _rate_limit_exceeded_handler
from slowapi.extension import RateLimitExceeded
from app.core.config import get_settings


app = FastAPI()
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

origins = {
    "http://localhost",
    "http://localhost:8000",
}
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.middleware("http")
async def validate_host(request, call_next):
    settings = get_settings()
    host = request.headers.get("host", "").split(":")[0]
    if settings.debug or host in settings.allowed_hosts:
        return await call_next(request)    
    raise HTTPException(status_code=400, detail="Host inválido")


app.include_router(health.router, prefix="/helth", tags=["halth"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)






