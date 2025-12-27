import logging
import os

from jose import JWTError, jwt
from starlette.exceptions import HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

logger = logging.getLogger(__name__)


class AuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        jwt_secret_raw = os.environ.get("JWT_SECRET_KEY")
        self.jwt_secret = (
            jwt_secret_raw.replace("\\n", "\n") if jwt_secret_raw else None
        )

    async def dispatch(self, request, call_next):
        # Skip authentication for health endpoint
        if request.url.path == "/health":
            return await call_next(request)

        try:
            token = request.headers.get("Authorization")
            if not token or not token.startswith("Bearer "):
                logger.warning("Missing or invalid Authorization header")
                raise HTTPException(status_code=401, detail="Not authenticated")
            token = token.replace("Bearer ", "")
            values = jwt.decode(
                token=token,
                key=self.jwt_secret,
                algorithms=["RS512"],
                options={"require_exp": True, "verify_exp": True, "verify_aud": False},
            )
            if values["scope"] != "mscopilot":
                logger.warning(f"Invalid scope: {values.get('scope')}")
                raise HTTPException(status_code=401, detail="Not authenticated")
            return await call_next(request)
        except JWTError as e:
            logger.error(f"JWTError: {e}")
            return JSONResponse(status_code=401, content={"error": "Not authenticated"})
        except Exception as exc:
            logger.error(f"Exception: {exc}")
            if isinstance(exc, HTTPException):
                return JSONResponse(
                    status_code=exc.status_code, content={"error": exc.detail}
                )
            return JSONResponse(
                status_code=500, content={"error": "Internal server error"}
            )
