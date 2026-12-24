"""What a connector is: something that lists the documents of one source."""

from collections.abc import AsyncIterator
from typing import Annotated, Protocol

from pydantic import BaseModel, Field, HttpUrl, StringConstraints


class SourceDocument(BaseModel):
    # Must stay the same when the document changes, because it is how updates find the old version.
    external_id: Annotated[str, StringConstraints(min_length=1, max_length=500)]
    title: Annotated[str, StringConstraints(min_length=1, max_length=200)]
    filename: str  # The ending, such as .md or .pdf, says how to read the data.
    data: bytes = Field(repr=False)
    url: HttpUrl | None = None  # Where people can open the original.


class Connector(Protocol):
    @property
    def name(self) -> str:
        """Identifies the source in the database. Never change it once in use."""
        ...

    def fetch(self) -> AsyncIterator[SourceDocument]:
        """Yield every document of the source. Raise if the list may be incomplete.

        Documents that are missing from a complete list are deleted.
        """
        ...
