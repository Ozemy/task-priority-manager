from datetime import datetime
from typing import Optional

from src.demo_data import load_demo_data
from src.task import TASK_STATUSES, Task
from src.task_manager import TaskManager


DATE_FORMAT = "%Y-%m-%d %H:%M"


def read_int(prompt: str, minimum: Optional[int] = None) -> int:
    value = int(input(prompt).strip())
    if minimum is not None and value < minimum:
        raise ValueError(f"Число должно быть не меньше {minimum}.")
    return value


def read_deadline(prompt: str) -> datetime:
    try:
        return datetime.strptime(input(prompt).strip(), DATE_FORMAT)
    except ValueError as error:
        raise ValueError("Введите дату в формате ГГГГ-ММ-ДД ЧЧ:ММ.") from error


def print_task(task: Task) -> None:
    print(task)


def print_tasks(tasks: list) -> None:
    if not tasks:
        print("Задач нет.")
        return
    for task in tasks:
        print_task(task)


def add_task(manager: TaskManager) -> None:
    task = manager.add_task(
        title=input("Название: "),
        priority=read_int("Приоритет (1-5): "),
        estimated_time=read_int("Примерное время выполнения в минутах: ", 1),
        deadline=read_deadline("Дедлайн (ГГГГ-ММ-ДД ЧЧ:ММ): "),
    )
    print(f"Задача добавлена с ID {task.id}.")


def delete_task(manager: TaskManager) -> None:
    task = manager.delete_task(read_int("ID задачи для удаления: ", 1))
    print(f"Задача «{task.title}» удалена.")


def update_task(manager: TaskManager) -> None:
    task_id = read_int("ID задачи для изменения: ", 1)
    current = manager.get_task(task_id)
    print("Оставьте поле пустым, чтобы сохранить текущее значение.")

    title_input = input(f"Название [{current.title}]: ").strip()
    priority_input = input(f"Приоритет [{current.priority}]: ").strip()
    time_input = input(
        f"Время выполнения в минутах [{current.estimated_time}]: "
    ).strip()
    deadline_input = input(
        f"Дедлайн [{current.deadline:{DATE_FORMAT}}]: "
    ).strip()
    print("Статусы: " + ", ".join(TASK_STATUSES))
    status_input = input(f"Статус [{current.status}]: ").strip()

    deadline = None
    if deadline_input:
        try:
            deadline = datetime.strptime(deadline_input, DATE_FORMAT)
        except ValueError as error:
            raise ValueError(
                "Введите дату в формате ГГГГ-ММ-ДД ЧЧ:ММ."
            ) from error

    updated = manager.update_task(
        task_id,
        title=title_input or None,
        priority=int(priority_input) if priority_input else None,
        estimated_time=int(time_input) if time_input else None,
        deadline=deadline,
        status=status_input or None,
    )
    print("Задача изменена:")
    print_task(updated)


def print_menu() -> None:
    print(
        "\nСистема управления задачами\n"
        "1. Добавить задачу\n"
        "2. Удалить задачу\n"
        "3. Изменить задачу\n"
        "4. Отменить последнее действие\n"
        "5. Добавить задачу в очередь выполнения\n"
        "6. Выполнить следующую задачу из очереди\n"
        "7. Вывести задачи по возрастанию дедлайна\n"
        "8. Найти задачу с самым ранним дедлайном\n"
        "9. Найти задачу с самым поздним дедлайном\n"
        "10. Показать все задачи\n"
        "11. Показать очередь выполнения\n"
        "12. Загрузить демонстрационные данные\n"
        "0. Выход"
    )


def run() -> None:
    manager = TaskManager()
    demo_loaded = False

    actions = {
        "1": lambda: add_task(manager),
        "2": lambda: delete_task(manager),
        "3": lambda: update_task(manager),
        "4": lambda: print(manager.undo_last_action()),
        "5": lambda: print(
            f"Задача {manager.enqueue_task(read_int('ID задачи: ', 1)).id} "
            "добавлена в очередь."
        ),
        "6": lambda: print(
            f"Выполнена задача: {manager.execute_next_task().title}"
        ),
        "7": lambda: print_tasks(manager.tasks_by_deadline()),
        "8": lambda: print_task(manager.earliest_task()),
        "9": lambda: print_task(manager.latest_task()),
        "10": lambda: print_tasks(manager.all_tasks()),
        "11": lambda: print_tasks(manager.queued_tasks()),
    }

    while True:
        print_menu()
        choice = input("Выберите пункт меню: ").strip()
        if choice == "0":
            print("Работа программы завершена.")
            break
        if choice == "12":
            if demo_loaded:
                print("Демонстрационные данные уже загружены.")
                continue
            load_demo_data(manager)
            demo_loaded = True
            print("Демонстрационные данные загружены.")
            continue

        action = actions.get(choice)
        if action is None:
            print("Неизвестный пункт меню.")
            continue
        try:
            action()
        except (ValueError, KeyError, LookupError, IndexError) as error:
            print(f"Ошибка: {error}")


if __name__ == "__main__":
    try:
        run()
    except (KeyboardInterrupt, EOFError):
        print("\nРабота программы завершена.")
