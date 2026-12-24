from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from ..db import SessionDep
from . import service
from .dependencies import CurrentUser, SettingsDep
from .models import User
from .schemas import Token, UserIn, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=201)
async def register(session: SessionDep, data: UserIn) -> User:
    return await service.register(session, data)


@router.post("/token")
async def sign_in(
    session: SessionDep,
    settings: SettingsDep,
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> Token:
    """Exchange an email (sent as `username`) and password for an access token."""
    user = await service.authenticate(session, form.username, form.password)
    if user is None:
        raise HTTPException(401, "Incorrect email or password", {"WWW-Authenticate": "Bearer"})
    return Token(access_token=service.create_access_token(user.id, settings))


@router.get("/me", response_model=UserOut)
async def me(user: CurrentUser) -> User:
    return user
