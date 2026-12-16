"""Lógica base de negocio para gestión de tareas."""


def normalize_title(title: str) -> str:
    """Elimina espacios y valida que el título no esté vacío."""
    cleaned = " ".join(title.split())
    if not cleaned:
        raise ValueError("El título de la tarea no puede estar vacío.")
    return cleaned


def completion_rate(tasks: list[dict[str, object]]) -> float:
    """Calcula el porcentaje de tareas completadas (0.0 a 100.0)."""
    if not tasks:
        return 0.0
    completed = sum(1 for task in tasks if task.get("done") is True)
    return round((completed / len(tasks)) * 100, 2)
