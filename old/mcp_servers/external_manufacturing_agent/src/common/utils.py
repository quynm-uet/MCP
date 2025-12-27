import logging
from functools import wraps

from fastapi import HTTPException

logger = logging.getLogger(__name__)


def handle_exceptions(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except ValueError as ve:
            logger.error("Value error:", exc_info=True)
            raise HTTPException(status_code=400, detail=str(ve))
        except HTTPException as he:
            logger.error("HTTP exception:", exc_info=True)
            raise he
        except Exception as e:
            logger.error("Unexpected error:", exc_info=True)
            raise HTTPException(status_code=500, detail=f"Internal Server Error: {e}")

    return wrapper
