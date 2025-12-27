import logging
import os

from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)


class AuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        jwt_secret_raw = os.environ.get("JWT_SECRET_KEY")
        self.jwt_secret = (
            jwt_secret_raw.replace("\\n", "\n") if jwt_secret_raw else None
        )

    async def dispatch(self, request, call_next):
        if request.url.path == "/health":
            return await call_next(request)
        return await call_next(request)


