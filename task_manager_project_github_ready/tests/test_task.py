import unittest
from datetime import datetime

from src.task import Task


class TaskTests(unittest.TestCase):
    def setUp(self) -> None:
        self.deadline = datetime(2026, 7, 1, 12, 0)

    def test_task_is_created(self) -> None:
        task = Task(1, "Тест", 3, 30, self.deadline)

        self.assertEqual(task.title, "Тест")
        self.assertEqual(task.status, "Новая")
        self.assertIsInstance(task.deadline, datetime)

    def test_invalid_task_data_raises_error(self) -> None:
        with self.assertRaises(ValueError):
            Task(1, "", 3, 30, self.deadline)
        with self.assertRaises(ValueError):
            Task(1, "Тест", 6, 30, self.deadline)
        with self.assertRaises(ValueError):
            Task(1, "Тест", 3, 0, self.deadline)


if __name__ == "__main__":
    unittest.main()
