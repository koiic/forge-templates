"""Accounts, passwords and access tokens."""

import secrets
from datetime import UTC, datetime, timedelta
from functools import cache
from uuid import UUID

import jwt
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from ..errors import ConflictError
from ..settings import Settings
from .models import User
from .schemas import UserIn

ALGORITHM = "HS256"
password_hash = PasswordHash.recommended()


@cache
def unknown_user_hash() -> str:
    return password_hash.hash(secrets.token_hex())


async def register(session: AsyncSession, data: UserIn) -> User:
    # Hashing is slow on purpose, so keep it off the event loop.
    hashed = await run_in_threadpool(password_hash.hash, data.password.get_secret_value())
    user = User(email=data.email, password_hash=hashed)
    session.add(user)
    try:
        await session.commit()
    except IntegrityError as error:
        raise ConflictError("Email already registered") from error
    return user


async def authenticate(session: AsyncSession, email: str, password: str) -> User | None:
    user = await session.scalar(select(User).where(User.email == email.lower()))
    # Do the same work for unknown emails, so response times do not reveal who has an account.
    hashed = user.password_hash if user else await run_in_threadpool(unknown_user_hash)
    valid = await run_in_threadpool(password_hash.verify, password, hashed)
    return user if valid else None


def create_access_token(user_id: UUID, settings: Settings) -> str:
    now = datetime.now(UTC)
    claims = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_minutes),
    }
    return jwt.encode(claims, settings.secret_key.get_secret_value(), algorithm=ALGORITHM)


def read_access_token(token: str, settings: Settings) -> UUID | None:
    """Return the user ID, or None if the token is invalid or expired."""
    try:
        claims = jwt.decode(
            token,
            settings.secret_key.get_secret_value(),
            algorithms=[ALGORITHM],
            options={"require": ["sub", "exp"]},
        )
        return UUID(claims["sub"])
    except jwt.InvalidTokenError, ValueError:
        return None
