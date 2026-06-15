from datetime import datetime
from typing import List

from src.task import Task
from src.task_manager import TaskManager


def load_demo_data(manager: TaskManager) -> List[Task]:
    """Добавляет несколько примеров и очищает историю отмены."""
    tasks = [
        manager.add_task(
            "Подготовить презентацию",
            priority=4,
            estimated_time=120,
            deadline=datetime(2026, 6, 20, 18, 0),
        ),
        manager.add_task(
            "Сдать лабораторную работу",
            priority=5,
            estimated_time=90,
            deadline=datetime(2026, 6, 18, 12, 0),
        ),
        manager.add_task(
            "Прочитать главу учебника",
            priority=2,
            estimated_time=45,
            deadline=datetime(2026, 6, 25, 20, 0),
        ),
    ]
    manager.clear_undo_history()
    return tasks
