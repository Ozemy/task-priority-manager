from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class _Node:
    deadline: datetime
    task_ids: List[int] = field(default_factory=list)
    left: Optional["_Node"] = None
    right: Optional["_Node"] = None


class DeadlineBST:
    """Бинарное дерево поиска, индексирующее задачи по дедлайну."""

    def __init__(self) -> None:
        self._root: Optional[_Node] = None

    def insert(self, deadline: datetime, task_id: int) -> None:
        self._root = self._insert_recursive(self._root, deadline, task_id)

    def _insert_recursive(
        self, node: Optional[_Node], deadline: datetime, task_id: int
    ) -> _Node:
        if node is None:
            return _Node(deadline=deadline, task_ids=[task_id])
        if deadline < node.deadline:
            node.left = self._insert_recursive(node.left, deadline, task_id)
        elif deadline > node.deadline:
            node.right = self._insert_recursive(node.right, deadline, task_id)
        elif task_id not in node.task_ids:
            node.task_ids.append(task_id)
        return node

    def remove(self, deadline: datetime, task_id: int) -> bool:
        if not self.contains(deadline, task_id):
            return False
        self._root = self._remove_recursive(self._root, deadline, task_id)
        return True

    def _remove_recursive(
        self, node: Optional[_Node], deadline: datetime, task_id: int
    ) -> Optional[_Node]:
        if node is None:
            return None
        if deadline < node.deadline:
            node.left = self._remove_recursive(node.left, deadline, task_id)
            return node
        if deadline > node.deadline:
            node.right = self._remove_recursive(node.right, deadline, task_id)
            return node

        node.task_ids.remove(task_id)
        if node.task_ids:
            return node
        if node.left is None:
            return node.right
        if node.right is None:
            return node.left

        successor = self._minimum_node(node.right)
        node.deadline = successor.deadline
        node.task_ids = list(successor.task_ids)
        node.right = self._delete_deadline_node(node.right, successor.deadline)
        return node

    def _delete_deadline_node(
        self, node: Optional[_Node], deadline: datetime
    ) -> Optional[_Node]:
        if node is None:
            return None
        if deadline < node.deadline:
            node.left = self._delete_deadline_node(node.left, deadline)
        elif deadline > node.deadline:
            node.right = self._delete_deadline_node(node.right, deadline)
        else:
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            successor = self._minimum_node(node.right)
            node.deadline = successor.deadline
            node.task_ids = list(successor.task_ids)
            node.right = self._delete_deadline_node(node.right, successor.deadline)
        return node

    def contains(self, deadline: datetime, task_id: int) -> bool:
        node = self._root
        while node is not None:
            if deadline < node.deadline:
                node = node.left
            elif deadline > node.deadline:
                node = node.right
            else:
                return task_id in node.task_ids
        return False

    def inorder(self) -> List[int]:
        """Возвращает ID по возрастанию дедлайна рекурсивным обходом."""
        result: List[int] = []
        self._inorder_recursive(self._root, result)
        return result

    def _inorder_recursive(self, node: Optional[_Node], result: List[int]) -> None:
        if node is None:
            return
        self._inorder_recursive(node.left, result)
        result.extend(sorted(node.task_ids))
        self._inorder_recursive(node.right, result)

    def minimum_ids(self) -> List[int]:
        if self._root is None:
            return []
        return list(self._minimum_node(self._root).task_ids)

    def maximum_ids(self) -> List[int]:
        if self._root is None:
            return []
        node = self._root
        while node.right is not None:
            node = node.right
        return list(node.task_ids)

    @staticmethod
    def _minimum_node(node: _Node) -> _Node:
        while node.left is not None:
            node = node.left
        return node
