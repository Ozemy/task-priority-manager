import unittest
from datetime import datetime, timedelta

from src.deadline_bst import DeadlineBST
from src.execution_queue import ExecutionQueue
from src.task import Task
from src.undo_stack import UndoAction, UndoStack


class UndoStackTests(unittest.TestCase):
    def test_stack_is_lifo(self) -> None:
        stack = UndoStack()
        first = UndoAction("add")
        second = UndoAction("delete")
        stack.push(first)
        stack.push(second)

        self.assertIs(stack.pop(), second)
        self.assertIs(stack.pop(), first)
        self.assertTrue(stack.is_empty())


class ExecutionQueueTests(unittest.TestCase):
    def test_queue_is_fifo(self) -> None:
        queue = ExecutionQueue()
        queue.enqueue(1)
        queue.enqueue(2)

        self.assertEqual(queue.dequeue(), 1)
        self.assertEqual(queue.dequeue(), 2)

    def test_duplicate_task_is_rejected(self) -> None:
        queue = ExecutionQueue()
        queue.enqueue(1)

        with self.assertRaises(ValueError):
            queue.enqueue(1)


class DeadlineBSTTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tree = DeadlineBST()
        self.base = datetime(2026, 7, 1)

    def test_recursive_inorder_returns_deadline_order(self) -> None:
        self.tree.insert(self.base + timedelta(days=2), 3)
        self.tree.insert(self.base, 1)
        self.tree.insert(self.base + timedelta(days=1), 2)

        self.assertEqual(self.tree.inorder(), [1, 2, 3])

    def test_tree_supports_equal_deadlines_and_remove(self) -> None:
        self.tree.insert(self.base, 2)
        self.tree.insert(self.base, 1)

        self.assertEqual(self.tree.inorder(), [1, 2])
        self.assertTrue(self.tree.remove(self.base, 1))
        self.assertEqual(self.tree.minimum_ids(), [2])

    def test_minimum_and_maximum(self) -> None:
        self.tree.insert(self.base + timedelta(days=1), 2)
        self.tree.insert(self.base, 1)
        self.tree.insert(self.base + timedelta(days=2), 3)

        self.assertEqual(self.tree.minimum_ids(), [1])
        self.assertEqual(self.tree.maximum_ids(), [3])

    def test_remove_node_with_two_children(self) -> None:
        self.tree.insert(self.base + timedelta(days=1), 2)
        self.tree.insert(self.base, 1)
        self.tree.insert(self.base + timedelta(days=2), 3)

        self.assertTrue(self.tree.remove(self.base + timedelta(days=1), 2))
        self.assertEqual(self.tree.inorder(), [1, 3])


if __name__ == "__main__":
    unittest.main()
