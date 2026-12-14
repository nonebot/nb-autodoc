from __future__ import annotations

from dataclasses import dataclass, field
from typing import NamedTuple


class MyError(Exception):
    def __init__(self, status: int = 0, message: str | None = None) -> None:
        self.status = status
        self.message = message


@dataclass
class Data:
    a: int
    b: str = "x"
    c: list[int] = field(default_factory=list)


class Point(NamedTuple):
    x: int
    y: int = 0
