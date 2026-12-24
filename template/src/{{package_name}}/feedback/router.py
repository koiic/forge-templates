from typing import Annotated

from fastapi import APIRouter
from pydantic import BaseModel, StringConstraints

from ..assistant.schemas import Question
from ..auth.dependencies import CurrentUser
from ..db import SessionDep
from .models import Feedback

router = APIRouter(prefix="/feedback", tags=["feedback"])


class FeedbackIn(Question):
    answer: Annotated[str, StringConstraints(max_length=20_000, pattern=r"^[^\x00]*$")]
    helpful: bool


class Saved(BaseModel):
    saved: bool = True


@router.post("", status_code=201)
async def give_feedback(session: SessionDep, user: CurrentUser, data: FeedbackIn) -> Saved:
    session.add(Feedback(owner_id=user.id, **data.model_dump()))
    await session.commit()
    return Saved()
