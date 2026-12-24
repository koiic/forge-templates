"""Example of a web API as a source. Copy it, and change the address and the field names.

It covers what most APIs need: a token, pages, rate limits and temporary failures.
"""

import asyncio
from collections.abc import AsyncIterator

import httpx2
from pydantic import BaseModel, HttpUrl, SecretStr

from .base import SourceDocument

ATTEMPTS = 4
MAX_WAIT = 60.0


class Article(BaseModel):
    id: int
    title: str
    body: str
    url: HttpUrl | None = None


class Page(BaseModel):
    """Checked on arrival, so a change in their API is an error here, not bad data later."""

    articles: list[Article]
    next_page: int | None


class HelpdeskConnector:
    name = "helpdesk"

    def __init__(
        self, base_url: str, token: SecretStr, transport: httpx2.AsyncBaseTransport | None = None
    ) -> None:
        self.base_url = base_url
        self.token = token
        self.transport = transport

    async def fetch(self) -> AsyncIterator[SourceDocument]:
        async with httpx2.AsyncClient(
            base_url=self.base_url,
            headers={"Authorization": f"Bearer {self.token.get_secret_value()}"},
            timeout=30,
            transport=self.transport,
        ) as client:
            number: int | None = 1
            while number is not None:
                response = await get(client, "/articles", {"page": number})
                page = Page.model_validate_json(response.content)
                for article in page.articles:
                    yield SourceDocument(
                        external_id=str(article.id),
                        title=article.title[:200],
                        filename="article.md",
                        data=article.body.encode(),
                        url=article.url,
                    )
                number = page.next_page


async def get(client: httpx2.AsyncClient, path: str, params: dict[str, int]) -> httpx2.Response:
    """Try again after rate limits and temporary failures. Other errors are raised at once."""
    for attempt in range(1, ATTEMPTS + 1):
        wait = float(2**attempt)
        try:
            response = await client.get(path, params=params)
        except httpx2.TransportError:
            if attempt == ATTEMPTS:
                raise
        else:
            temporary = response.status_code == 429 or response.status_code >= 500
            if not temporary or attempt == ATTEMPTS:
                return response.raise_for_status()
            retry_after = response.headers.get("retry-after", "")
            wait = float(retry_after) if retry_after.isdecimal() else wait
        await asyncio.sleep(min(wait, MAX_WAIT))
    raise AssertionError("unreachable")
