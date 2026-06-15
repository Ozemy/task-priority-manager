from collections import deque
from typing import Deque, List, Optional


class ExecutionQueue:
    """FIFO-очередь идентификаторов задач."""

    def __init__(self) -> None:
        self._items: Deque[int] = deque()

    def enqueue(self, task_id: int) -> None:
        if task_id in self._items:
            raise ValueError("Задача уже находится в очереди.")
        self._items.append(task_id)

    def dequeue(self) -> int:
        if self.is_empty():
            raise IndexError("Очередь выполнения пуста.")
        return self._items.popleft()

    def remove(self, task_id: int) -> Optional[int]:
        """Удаляет ID и возвращает его прежний индекс."""
        try:
            index = self._items.index(task_id)
        except ValueError:
            return None
        self._items.remove(task_id)
        return index

    def insert(self, index: int, task_id: int) -> None:
        if task_id in self._items:
            return
        items = list(self._items)
        items.insert(min(max(index, 0), len(items)), task_id)
        self._items = deque(items)

    def position(self, task_id: int) -> Optional[int]:
        try:
            return self._items.index(task_id)
        except ValueError:
            return None

    def is_empty(self) -> bool:
        return not self._items

    def to_list(self) -> List[int]:
        return list(self._items)

    def __len__(self) -> int:
        return len(self._items)
