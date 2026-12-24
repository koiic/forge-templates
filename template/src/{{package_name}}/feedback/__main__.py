"""Prints the questions with unhelpful answers as eval cases: `make feedback`.

Add the expected document and facts to each, and move them to evals/cases.yaml.
"""

import asyncio
import json

from sqlalchemy import select

from ..auth import models as _users  # noqa: F401 (other tables refer to users)
from ..db import create_engine, create_session_factory
from ..settings import Settings
from .models import Feedback


async def main() -> None:
    engine = create_engine(Settings().database_url)
    async with create_session_factory(engine)() as session:
        query = select(Feedback).where(Feedback.helpful.is_(False)).order_by(Feedback.id)
        for item in await session.scalars(query):
            # JSON strings are also valid YAML.
            print(f"# Answered: {json.dumps(item.answer[:300], ensure_ascii=False)}")
            print(f"- question: {json.dumps(item.question, ensure_ascii=False)}")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
