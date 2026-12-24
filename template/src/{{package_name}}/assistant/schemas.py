from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, StringConstraints


class Question(BaseModel):
    question: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True, min_length=1, max_length=2_000, pattern=r"^[^\x00]*$"
        ),
    ]


class Source(BaseModel):
    number: int
    document_id: UUID
    title: str
    text: str


class Answer(BaseModel):
    """An answer whose [1]-style markers refer to `sources` by number."""

    answer: str
    sources: list[Source]
