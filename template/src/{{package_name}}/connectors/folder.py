"""Reads documents from a folder, such as a mounted network drive."""

from collections.abc import AsyncIterator
from pathlib import Path

from starlette.concurrency import run_in_threadpool

from .base import SourceDocument

SUFFIXES = {".md", ".txt", ".pdf"}


class FolderConnector:
    name = "folder"

    def __init__(self, folder: Path) -> None:
        self.folder = folder

    async def fetch(self) -> AsyncIterator[SourceDocument]:
        for path in await run_in_threadpool(self._list):
            yield SourceDocument(
                external_id=path.relative_to(self.folder).as_posix(),
                title=path.name[-200:],
                filename=path.name,
                data=await run_in_threadpool(path.read_bytes),
            )

    def _list(self) -> list[Path]:
        if not self.folder.is_dir():
            raise FileNotFoundError(f"{self.folder} is not a folder")
        return sorted(
            path
            for path in self.folder.rglob("*")
            if path.suffix.lower() in SUFFIXES and path.is_file()
        )
