from collections.abc import Sequence
from uuid import UUID

from fastapi import APIRouter

from ..auth.dependencies import CurrentUser
from ..db import SessionDep
from . import service
from .models import ApiKey
from .schemas import KeyIn, KeyOut, NewKey

router = APIRouter(prefix="/keys", tags=["keys"])


@router.post("", status_code=201)
async def create_key(session: SessionDep, user: CurrentUser, data: KeyIn) -> NewKey:
    record, key = await service.create_key(session, user.id, data.name)
    return NewKey(**KeyOut.model_validate(record).model_dump(), key=key)


@router.get("", response_model=list[KeyOut])
async def list_keys(session: SessionDep, user: CurrentUser) -> Sequence[ApiKey]:
    return await service.list_keys(session, user.id)


@router.delete("/{key_id}", status_code=204)
async def delete_key(session: SessionDep, user: CurrentUser, key_id: UUID) -> None:
    await service.delete_key(session, user.id, key_id)
