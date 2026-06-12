from fastapi import Request
from fastapi.responses import JSONResponse
from logger import logger

async def catch_exception_middleware(request: Request, call_next):
    try:
        # Try to process the request normally
        return await call_next(request)
    
    except Exception as exc:
        # If anything crashes, log it and return clean error
        logger.exception(f"Unhandled exception: {exc}")
        return JSONResponse(
            status_code=500,
            content={"error": str(exc)}
        )