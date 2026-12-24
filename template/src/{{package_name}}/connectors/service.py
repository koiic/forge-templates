"""Copies a source into the database, so that search sees what the source has now.

Synced documents have no owner: everyone who can sign in can search them.
"""

import hashlib
from dataclasses import dataclass

import structlog
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from starlette.concurrency import run_in_threadpool

from ..documents.models import Document
from ..documents.service import make_chunks
from ..documents.text import extract_text
from ..errors import InvalidInputError
from ..settings import Settings
from .base import Connector, SourceDocument
from .folder import FolderConnector
from .helpdesk import HelpdeskConnector

log = structlog.get_logger(__name__)


@dataclass
class Result:
    saved: int = 0
    unchanged: int = 0
    skipped: int = 0
    deleted: int = 0


def configured(settings: Settings) -> list[Connector]:
    """The connectors that have settings. Add new ones here."""
    connectors: list[Connector] = []
    if settings.source_dir:
        connectors.append(FolderConnector(settings.source_dir))
    if settings.helpdesk_url and settings.helpdesk_token:
        connectors.append(HelpdeskConnector(settings.helpdesk_url, settings.helpdesk_token))
    return connectors


async def sync(factory: async_sessionmaker[AsyncSession], connector: Connector) -> Result:
    """Safe to run again at any time, also after a run that stopped halfway."""
    result = Result()
    async with factory() as session:
        rows = await session.execute(
            select(Document.external_id, Document.content_hash).where(
                Document.source == connector.name
            )
        )
        known = {row[0]: row[1] for row in rows}

    seen: set[str] = set()
    async for item in connector.fetch():
        seen.add(item.external_id)
        try:
            text = await run_in_threadpool(extract_text, item.filename, item.data)
        except InvalidInputError as error:
            # One bad file must not stop the others. An earlier good version stays.
            log.warning("document_skipped", document=item.external_id, reason=str(error))
            result.skipped += 1
            continue
        fingerprint = f"{item.title}\n{item.url}\n{text}"
        content_hash = hashlib.sha256(fingerprint.encode()).hexdigest()
        if known.get(item.external_id) == content_hash:
            result.unchanged += 1
            continue
        await _replace(factory, connector.name, item, text, content_hash)
        result.saved += 1

    # Getting here means that the list was complete, so what is missing was deleted at the source.
    if known and not seen:
        raise RuntimeError(f"{connector.name} returned nothing. Refusing to delete everything.")
    if gone := known.keys() - seen:
        async with factory() as session:
            await session.execute(
                delete(Document).where(
                    Document.source == connector.name, Document.external_id.in_(gone)
                )
            )
            await session.commit()
        result.deleted = len(gone)
    return result


async def _replace(
    factory: async_sessionmaker[AsyncSession],
    source: str,
    item: SourceDocument,
    text: str,
    content_hash: str,
) -> None:
    title = item.title.replace("\x00", "")
    chunks = await make_chunks(title, text)
    document = Document(
        source=source,
        external_id=item.external_id,
        title=title,
        url=str(item.url) if item.url else None,
        content_hash=content_hash,
    )
    # One transaction, so that people never search a document that is half replaced.
    async with factory() as session:
        await session.execute(
            delete(Document).where(
                Document.source == source, Document.external_id == item.external_id
            )
        )
        session.add(document)
        await session.flush()
        for chunk in chunks:
            chunk.document_id = document.id
        session.add_all(chunks)
        await session.commit()
