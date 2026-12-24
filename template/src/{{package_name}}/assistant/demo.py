"""Stands in for Claude in demo mode: it quotes the best passage, so no API key is needed."""

import re
from xml.sax.saxutils import unescape

from pydantic_ai.messages import (
    ModelMessage,
    ModelRequest,
    ModelResponse,
    TextPart,
    ToolCallPart,
    ToolReturnPart,
    UserPromptPart,
)
from pydantic_ai.models.function import AgentInfo, FunctionModel

SOURCE = re.compile(r"<source number=\"(\d+)\"[^>]*>\n(.*?)\n</source>", re.DOTALL)


def reply(messages: list[ModelMessage], _info: AgentInfo) -> ModelResponse:
    parts = [part for m in messages if isinstance(m, ModelRequest) for part in m.parts]
    results = [part for part in parts if isinstance(part, ToolReturnPart)]
    if not results:
        question = next(str(part.content) for part in parts if isinstance(part, UserPromptPart))
        return ModelResponse([ToolCallPart("search_documents", {"query": question})])
    found = SOURCE.search(str(results[-1].content))
    if not found:
        return ModelResponse([TextPart("I found nothing about that in the documents.")])
    number, text = found.groups()
    return ModelResponse([TextPart(f"The closest passage says:\n\n{unescape(text)} [{number}]")])


def build_demo_model() -> FunctionModel:
    return FunctionModel(reply, model_name="demo")
