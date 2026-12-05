
import os
import jwt
import hashlib

from datetime import datetime, timezone
from pathlib import Path
from dotenv import load_dotenv

from fastapi import HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer, APIKeyHeader
from sqlalchemy import select

from dbEngine import (
    SessionLocal,
    User as UserModel,
    UserSession as UserSessionModel,
    APIKey as APIKeyModel
)
# JWT CONFIGURATION

env_path = Path(__file__).resolve().parent / ".env"

load_dotenv(
    dotenv_path=env_path,
    override=False,
    encoding="utf-8-sig"
)

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")

if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY is missing from environment configuration")

if len(SECRET_KEY) < 32:
    raise RuntimeError("SECRET_KEY must be at least 32 characters long")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
# GET CURRENT USER

# GET CURRENT USER

async def get_current_user(
    token: str = Depends(oauth2_scheme)
):

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = payload.get("sub")
        session_id = payload.get("session_id")

        if user_id is None or session_id is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication credentials"
            )

        user_id = int(user_id)
        session_id = int(session_id)

    except (jwt.InvalidTokenError, TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    async with SessionLocal() as session:

        # CHECK USER
        user = await session.get(UserModel, user_id)

        if user is None or not user.is_active:
            raise HTTPException(
                status_code=401,
                detail="User not found or inactive"
            )

        # CHECK DATABASE SESSION
        statement = select(UserSessionModel).where(
            UserSessionModel.id == session_id,
            UserSessionModel.user_id == user_id,
            UserSessionModel.is_active == True
        )

        user_session = await session.scalar(statement)

        if user_session is None:
            raise HTTPException(
                status_code=401,
                detail="Session is invalid or inactive"
            )

        # CHECK SESSION EXPIRATION
        current_time = datetime.now(timezone.utc).replace(
            tzinfo=None
        )

        if user_session.expires_at <= current_time:
            user_session.is_active = False
            await session.commit()

            raise HTTPException(
                status_code=401,
                detail="Session has expired"
            )

        return user

# GET CURRENT ADMIN

async def get_current_admin(
    current_user: UserModel = Depends(get_current_user)
):

    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Access denied. Admin privileges required."
        )

    return current_user
# API KEY AUTHENTICATION

api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)


async def verify_api_key(
    api_key: str = Depends(api_key_header)
):
    if not api_key:
        raise HTTPException(
            status_code=401,
            detail="API Key is missing"
        )

    api_key_hash = hashlib.sha256(
        api_key.encode()
    ).hexdigest()

    async with SessionLocal() as session:
        statement = select(APIKeyModel).where(
            APIKeyModel.key_hash == api_key_hash,
            APIKeyModel.is_active == True
        )

        stored_api_key = await session.scalar(statement)

        if stored_api_key is None:
            raise HTTPException(
                status_code=403,
                detail="Invalid or inactive API Key"
            )

        return stored_api_key