from dataclasses import dataclass
from datetime import datetime


TASK_STATUSES = ("Новая", "В очереди", "Выполнена")


@dataclass
class Task:
    """Задача, которой управляет приложение."""

    id: int
    title: str
    priority: int
    estimated_time: int
    deadline: datetime
    status: str = "Новая"

    def __post_init__(self) -> None:
        if self.id <= 0:
            raise ValueError("ID задачи должен быть положительным числом.")
        if not self.title.strip():
            raise ValueError("Название задачи не может быть пустым.")
        self.title = self.title.strip()
        if not 1 <= self.priority <= 5:
            raise ValueError("Приоритет должен быть числом от 1 до 5.")
        if self.estimated_time <= 0:
            raise ValueError("Время выполнения должно быть больше нуля.")
        if not isinstance(self.deadline, datetime):
            raise TypeError("Дедлайн должен иметь тип datetime.")
        if self.status not in TASK_STATUSES:
            raise ValueError(
                f"Неизвестный статус. Допустимые статусы: {', '.join(TASK_STATUSES)}."
            )

    def __str__(self) -> str:
        return (
            f"[{self.id}] {self.title} | приоритет: {self.priority} | "
            f"время: {self.estimated_time} мин. | "
            f"дедлайн: {self.deadline:%Y-%m-%d %H:%M} | статус: {self.status}"
        )
