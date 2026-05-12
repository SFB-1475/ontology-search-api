from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class SearchDocument:
    """One normalized item that can be indexed and returned from search."""

    id: str
    source: str
    search_text: str
    fields: dict
    url: str | None = None


class SearchSource(Protocol):
    """Source adapter that turns backend-specific data into search documents."""

    def documents(self) -> list[SearchDocument]:
        ...
