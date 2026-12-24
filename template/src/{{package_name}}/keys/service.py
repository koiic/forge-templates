"""Personal keys for the MCP server. Every query is limited to the owner's keys."""

import hashlib
import secrets
from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..errors import NotFoundError
from .models import ApiKey

LIFETIME = timedelta(days=90)


def hash_key(key: str) -> str:
    # Keys are long and random, so unlike passwords they do not need a slow hash.
    return hashlib.sha256(key.encode()).hexdigest()


async def create_key(session: AsyncSession, owner_id: UUID, name: str) -> tuple[ApiKey, str]:
    key = f"key_{secrets.token_urlsafe(32)}"
    record = ApiKey(
        owner_id=owner_id,
        name=name,
        key_hash=hash_key(key),
        expires_at=datetime.now(UTC) + LIFETIME,
    )
    session.add(record)
    await session.commit()
    return record, key


async def list_keys(session: AsyncSession, owner_id: UUID) -> Sequence[ApiKey]:
    query = select(ApiKey).where(ApiKey.owner_id == owner_id).order_by(ApiKey.id.desc())
    return (await session.scalars(query)).all()


async def delete_key(session: AsyncSession, owner_id: UUID, key_id: UUID) -> None:
    query = delete(ApiKey).where(ApiKey.id == key_id, ApiKey.owner_id == owner_id)
    if await session.scalar(query.returning(ApiKey.id)) is None:
        raise NotFoundError("Key not found")
    await session.commit()


async def find_owner(session: AsyncSession, key: str) -> UUID | None:
    query = select(ApiKey.owner_id).where(
        ApiKey.key_hash == hash_key(key), ApiKey.expires_at > datetime.now(UTC)
    )
    return await session.scalar(query)
