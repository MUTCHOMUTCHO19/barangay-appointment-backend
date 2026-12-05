
from fastapi import FastAPI, HTTPException, Depends, Request, Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone

import jwt
import os
import secrets
import hashlib

from routers.users import router as users_router
from routers.services import router as services_router
from routers.schedules import router as schedules_router
from routers.appointments import router as appointments_router
from routers.notifications import router as notifications_router
from routers.api_keys import router as api_keys_router

from dbEngine import (
    create_tables,
    create_admin,
    SessionLocal,
    User as UserModel,
    UserSession as UserSessionModel,
    password_hasher
)


# APPLICATION STARTUP
@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    await create_admin()
    yield


# CREATE FASTAPI APPLICATION
app = FastAPI(
    lifespan=lifespan,
    swagger_ui_parameters={
        "persistAuthorization": True
    }
)


# REGISTER API ROUTERS
app.include_router(users_router)
app.include_router(services_router)
app.include_router(schedules_router)
app.include_router(appointments_router)
app.include_router(notifications_router)
app.include_router(api_keys_router)


# JWT CONFIGURATION
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)


# CREATE ACCESS TOKEN
def create_access_token(data: dict):
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return encoded_jwt

# LOGIN
@app.post("/login")
async def login(
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends()
):
    async with SessionLocal() as session:

        statement = select(UserModel).where(
            UserModel.email == form_data.username
        )

        user = await session.scalar(statement)

        if (
            user is None
            or not user.is_active
            or not password_hasher.verify(
                form_data.password,
                user.password_hash
            )
        ):
            raise HTTPException(
                status_code=401,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"}
            )

        # CREATE SESSION TOKEN
        session_token = secrets.token_urlsafe(32)

        session_token_hash = hashlib.sha256(
            session_token.encode()
        ).hexdigest()

        session_expiration = (
            datetime.now(timezone.utc).replace(tzinfo=None)
            + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        )

        # SAVE SESSION TO DATABASE
        new_session = UserSessionModel(
            user_id=user.id,
            session_token_hash=session_token_hash,
            expires_at=session_expiration,
            is_active=True
        )

        session.add(new_session)
        await session.commit()
        await session.refresh(new_session)

        # CREATE JWT ACCESS TOKEN
        access_token = create_access_token(
            data={
                "sub": str(user.id),
                "session_id": str(new_session.id)
            }
        )

        # CREATE HTTP COOKIE
        response.set_cookie(
            key="session_id",
            value=session_token,
            httponly=True,
            secure=os.getenv("ENVIRONMENT", "development") == "production",
            samesite="lax",
            max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            path="/"
        )

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "full_name": user.full_name,
                "email": user.email,
                "role": user.role
            }
        }

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "full_name": user.full_name,
                "email": user.email,
                "role": user.role
            }
        }


# VERIFY USER SESSION
@app.get("/session")
async def verify_session(request: Request):

    session_token = request.cookies.get("session_id")

    if not session_token:
        raise HTTPException(
            status_code=401,
            detail="Session cookie not found"
        )

    session_token_hash = hashlib.sha256(
        session_token.encode()
    ).hexdigest()

    async with SessionLocal() as session:

        statement = select(UserSessionModel).where(
            UserSessionModel.session_token_hash == session_token_hash,
            UserSessionModel.is_active == True
        )

        user_session = await session.scalar(statement)

        if user_session is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid or inactive session"
            )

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

        user_statement = select(UserModel).where(
            UserModel.id == user_session.user_id
        )

        user = await session.scalar(user_statement)

        if user is None or not user.is_active:
            raise HTTPException(
                status_code=401,
                detail="User account is inactive"
            )

        return {
            "message": "Session is valid",
            "user": {
                "id": user.id,
                "full_name": user.full_name,
                "email": user.email,
                "role": user.role
            },
            "session": {
                "id": user_session.id,
                "is_active": user_session.is_active,
                "expires_at": user_session.expires_at
            }
        }


# LOGOUT USER SESSION
@app.post("/logout")
async def logout(
    request: Request,
    response: Response
):

    session_token = request.cookies.get("session_id")

    if session_token:

        session_token_hash = hashlib.sha256(
            session_token.encode()
        ).hexdigest()

        async with SessionLocal() as session:

            statement = select(UserSessionModel).where(
                UserSessionModel.session_token_hash == session_token_hash,
                UserSessionModel.is_active == True
            )

            user_session = await session.scalar(statement)

            if user_session:
                user_session.is_active = False
                await session.commit()

    response.delete_cookie(
        key="session_id",
        path="/"
    )

    return {
        "message": "Logged out successfully"
    }
