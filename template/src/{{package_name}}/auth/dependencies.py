from typing import Annotated

from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer

from ..db import SessionDep
from ..settings import Settings
from .models import User
from .service import read_access_token


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


SettingsDep = Annotated[Settings, Depends(get_settings)]
TokenDep = Annotated[str, Depends(OAuth2PasswordBearer(tokenUrl="auth/token"))]


async def get_current_user(session: SessionDep, settings: SettingsDep, token: TokenDep) -> User:
    user_id = read_access_token(token, settings)
    user = await session.get(User, user_id) if user_id else None
    if user is None:
        raise HTTPException(401, "Invalid or expired token", {"WWW-Authenticate": "Bearer"})
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
