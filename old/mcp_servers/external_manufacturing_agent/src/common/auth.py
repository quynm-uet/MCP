import logging
import os

from fastapi import Header, HTTPException
from jose import JWTError, jwt
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger(__name__)


class JWTAuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, required_scope: str = "mscopilot"):
        super().__init__(app)
        self.required_scope = required_scope
        jwt_secret_raw = os.environ.get("JWT_SECRET_KEY")
        self.jwt_secret = jwt_secret_raw.replace("\\n", "\n") if jwt_secret_raw else None

    async def dispatch(self, request: Request, call_next):
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return Response("Unauthorized", status_code=401)

        token = auth_header.replace("Bearer ", "")
        try:
            payload = jwt.decode(
                token=token,
                key=self.jwt_secret,
                algorithms=["RS512"],
                options={"require_exp": True, "verify_exp": True, "verify_aud": False},
            )
            if payload.get("scope") != self.required_scope:
                return Response("Invalid scope", status_code=403)
        except JWTError:
            return Response("Invalid token", status_code=401)
        except Exception:
            return Response("Internal Server Error", status_code=500)

        return await call_next(request)


async def get_current_user(authorization: str = Header(...)) -> dict:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid auth header")

    token = authorization.replace("Bearer ", "")
    jwt_secret_raw = os.environ.get("JWT_SECRET_KEY")
    jwt_secret = jwt_secret_raw.replace("\\n", "\n") if jwt_secret_raw else None

    try:
        values = jwt.decode(
            token=token,
            key=jwt_secret,
            algorithms=["RS512"],
            options={"require_exp": True, "verify_exp": True, "verify_aud": False},
        )
        if values["scope"] != "mscopilot":
            raise HTTPException(status_code=401, detail="Invalid scope")
        return values
    except JWTError as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")
