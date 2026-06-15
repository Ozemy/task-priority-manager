from dataclasses import dataclass
from typing import List, Optional

from src.task import Task


@dataclass
class UndoAction:
    """Описание изменения, которое можно отменить."""

    action_type: str
    before: Optional[Task] = None
    after: Optional[Task] = None
    queue_index: Optional[int] = None


class UndoStack:
    """Стек действий LIFO."""

    def __init__(self) -> None:
        self._items: List[UndoAction] = []

    def push(self, action: UndoAction) -> None:
        self._items.append(action)

    def pop(self) -> UndoAction:
        if self.is_empty():
            raise IndexError("Стек отмены пуст.")
        return self._items.pop()

    def is_empty(self) -> bool:
        return not self._items

    def clear(self) -> None:
        self._items.clear()

    def __len__(self) -> int:
        return len(self._items)
