"""Syncs every configured source once: `make sync`. Run it on a schedule in production."""

import asyncio
import sys
from dataclasses import asdict

import structlog

from ..auth import models as _users  # noqa: F401 (other tables refer to users)
from ..db import create_engine, create_session_factory
from ..log import configure_logging
from ..settings import Settings
from .service import configured, sync

log = structlog.get_logger(__name__)


async def main() -> int:
    settings = Settings()
    configure_logging(settings.log_level)
    connectors = configured(settings)
    if not connectors:
        log.error("no_sources", hint="Set SOURCE_DIR, or HELPDESK_URL and HELPDESK_TOKEN")
        return 1

    engine = create_engine(settings.database_url)
    failures = 0
    for connector in connectors:
        try:
            result = await sync(create_session_factory(engine), connector)
        except Exception:
            # The other sources should still be updated.
            log.exception("sync_failed", source=connector.name)
            failures += 1
        else:
            log.info("sync_finished", source=connector.name, **asdict(result))
    await engine.dispose()
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
