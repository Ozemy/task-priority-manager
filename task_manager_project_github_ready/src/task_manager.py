from dataclasses import replace
from datetime import datetime
from typing import Dict, List, Optional

from src.deadline_bst import DeadlineBST
from src.execution_queue import ExecutionQueue
from src.task import TASK_STATUSES, Task
from src.undo_stack import UndoAction, UndoStack


class TaskManager:
    """Координирует задачи и используемые структуры данных."""

    def __init__(self) -> None:
        self._tasks: Dict[int, Task] = {}
        self._next_id = 1
        self._undo_stack = UndoStack()
        self._execution_queue = ExecutionQueue()
        self._deadline_tree = DeadlineBST()

    def add_task(
        self,
        title: str,
        priority: int,
        estimated_time: int,
        deadline: datetime,
        status: str = "Новая",
    ) -> Task:
        task = Task(
            id=self._next_id,
            title=title,
            priority=priority,
            estimated_time=estimated_time,
            deadline=deadline,
            status=status,
        )
        self._next_id += 1
        self._tasks[task.id] = task
        self._deadline_tree.insert(task.deadline, task.id)
        self._undo_stack.push(UndoAction("add", after=replace(task)))
        return task

    def get_task(self, task_id: int) -> Task:
        try:
            return self._tasks[task_id]
        except KeyError as error:
            raise KeyError(f"Задача с ID {task_id} не найдена.") from error

    def delete_task(self, task_id: int) -> Task:
        task = self.get_task(task_id)
        queue_index = self._execution_queue.remove(task_id)
        self._deadline_tree.remove(task.deadline, task.id)
        del self._tasks[task_id]
        self._undo_stack.push(
            UndoAction("delete", before=replace(task), queue_index=queue_index)
        )
        return task

    def update_task(
        self,
        task_id: int,
        *,
        title: Optional[str] = None,
        priority: Optional[int] = None,
        estimated_time: Optional[int] = None,
        deadline: Optional[datetime] = None,
        status: Optional[str] = None,
    ) -> Task:
        current = self.get_task(task_id)
        before = replace(current)
        queue_index = self._execution_queue.position(task_id)
        updated = replace(
            current,
            title=current.title if title is None else title,
            priority=current.priority if priority is None else priority,
            estimated_time=(
                current.estimated_time
                if estimated_time is None
                else estimated_time
            ),
            deadline=current.deadline if deadline is None else deadline,
            status=current.status if status is None else status,
        )

        self._deadline_tree.remove(current.deadline, task_id)
        self._tasks[task_id] = updated
        self._deadline_tree.insert(updated.deadline, task_id)
        if updated.status == "В очереди":
            if self._execution_queue.position(task_id) is None:
                self._execution_queue.enqueue(task_id)
        else:
            self._execution_queue.remove(task_id)
        self._undo_stack.push(
            UndoAction(
                "update",
                before=before,
                after=replace(updated),
                queue_index=queue_index,
            )
        )
        return updated

    def undo_last_action(self) -> str:
        action = self._undo_stack.pop()

        if action.action_type == "add" and action.after is not None:
            task_id = action.after.id
            task = self._tasks.get(task_id)
            if task is not None:
                self._execution_queue.remove(task_id)
                self._deadline_tree.remove(task.deadline, task_id)
                del self._tasks[task_id]
            return f"Добавление задачи {task_id} отменено."

        if action.action_type == "delete" and action.before is not None:
            task = replace(action.before)
            self._tasks[task.id] = task
            self._deadline_tree.insert(task.deadline, task.id)
            if action.queue_index is not None:
                self._execution_queue.insert(action.queue_index, task.id)
            return f"Удаление задачи {task.id} отменено."

        if action.action_type == "update" and action.before is not None:
            task_id = action.before.id
            current = self.get_task(task_id)
            self._deadline_tree.remove(current.deadline, task_id)
            restored = replace(action.before)
            self._tasks[task_id] = restored
            self._deadline_tree.insert(restored.deadline, task_id)
            self._execution_queue.remove(task_id)
            if action.queue_index is not None:
                self._execution_queue.insert(action.queue_index, task_id)
            return f"Изменение задачи {task_id} отменено."

        raise RuntimeError("Не удалось отменить неизвестное действие.")

    def enqueue_task(self, task_id: int) -> Task:
        task = self.get_task(task_id)
        if task.status == "Выполнена":
            raise ValueError("Выполненную задачу нельзя добавить в очередь.")
        self._execution_queue.enqueue(task_id)
        task.status = "В очереди"
        return task

    def execute_next_task(self) -> Task:
        task_id = self._execution_queue.dequeue()
        task = self.get_task(task_id)
        task.status = "Выполнена"
        return task

    def tasks_by_deadline(self) -> List[Task]:
        return [
            self._tasks[task_id]
            for task_id in self._deadline_tree.inorder()
            if task_id in self._tasks
        ]

    def earliest_task(self) -> Task:
        task_ids = self._deadline_tree.minimum_ids()
        if not task_ids:
            raise LookupError("Список задач пуст.")
        return self._tasks[min(task_ids)]

    def latest_task(self) -> Task:
        task_ids = self._deadline_tree.maximum_ids()
        if not task_ids:
            raise LookupError("Список задач пуст.")
        return self._tasks[min(task_ids)]

    def all_tasks(self) -> List[Task]:
        return [self._tasks[task_id] for task_id in sorted(self._tasks)]

    def queued_tasks(self) -> List[Task]:
        return [
            self._tasks[task_id]
            for task_id in self._execution_queue.to_list()
            if task_id in self._tasks
        ]

    def clear_undo_history(self) -> None:
        self._undo_stack.clear()

    @property
    def available_statuses(self) -> tuple:
        return TASK_STATUSES
