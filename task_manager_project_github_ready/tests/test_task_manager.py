import unittest
from datetime import datetime, timedelta

from src.task_manager import TaskManager


class TaskManagerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.manager = TaskManager()
        self.base = datetime(2026, 7, 1, 12, 0)

    def add_task(self, title: str = "Задача", days: int = 0):
        return self.manager.add_task(
            title=title,
            priority=3,
            estimated_time=30,
            deadline=self.base + timedelta(days=days),
        )

    def test_add_update_delete(self) -> None:
        task = self.add_task()
        updated = self.manager.update_task(task.id, title="Новое название")

        self.assertEqual(updated.title, "Новое название")
        deleted = self.manager.delete_task(task.id)
        self.assertEqual(deleted.id, task.id)
        with self.assertRaises(KeyError):
            self.manager.get_task(task.id)

    def test_undo_add(self) -> None:
        task = self.add_task()

        self.manager.undo_last_action()

        with self.assertRaises(KeyError):
            self.manager.get_task(task.id)

    def test_undo_delete_restores_task_and_queue_position(self) -> None:
        first = self.add_task("Первая")
        second = self.add_task("Вторая")
        self.manager.enqueue_task(first.id)
        self.manager.enqueue_task(second.id)
        self.manager.delete_task(first.id)

        self.manager.undo_last_action()

        self.assertEqual(self.manager.get_task(first.id).title, "Первая")
        self.assertEqual(
            [task.id for task in self.manager.queued_tasks()],
            [first.id, second.id],
        )

    def test_undo_update_restores_deadline_and_fields(self) -> None:
        task = self.add_task()
        self.manager.update_task(
            task.id,
            title="Изменено",
            deadline=self.base + timedelta(days=5),
        )

        self.manager.undo_last_action()

        restored = self.manager.get_task(task.id)
        self.assertEqual(restored.title, "Задача")
        self.assertEqual(restored.deadline, self.base)

    def test_execution_queue_changes_status(self) -> None:
        first = self.add_task("Первая")
        second = self.add_task("Вторая")
        self.manager.enqueue_task(first.id)
        self.manager.enqueue_task(second.id)

        executed = self.manager.execute_next_task()

        self.assertEqual(executed.id, first.id)
        self.assertEqual(executed.status, "Выполнена")
        self.assertEqual(self.manager.queued_tasks()[0].id, second.id)

    def test_update_status_and_undo_keep_queue_in_sync(self) -> None:
        task = self.add_task()

        self.manager.update_task(task.id, status="В очереди")
        self.assertEqual([item.id for item in self.manager.queued_tasks()], [task.id])

        self.manager.undo_last_action()
        self.assertEqual(self.manager.get_task(task.id).status, "Новая")
        self.assertEqual(self.manager.queued_tasks(), [])

    def test_deadline_queries(self) -> None:
        late = self.add_task("Поздняя", days=5)
        early = self.add_task("Ранняя", days=1)
        middle = self.add_task("Средняя", days=3)

        ordered = self.manager.tasks_by_deadline()

        self.assertEqual(
            [task.id for task in ordered],
            [early.id, middle.id, late.id],
        )
        self.assertEqual(self.manager.earliest_task().id, early.id)
        self.assertEqual(self.manager.latest_task().id, late.id)

    def test_empty_deadline_queries_raise_error(self) -> None:
        with self.assertRaises(LookupError):
            self.manager.earliest_task()
        with self.assertRaises(LookupError):
            self.manager.latest_task()


if __name__ == "__main__":
    unittest.main()
