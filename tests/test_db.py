"""Pruebas de integración contra la base de datos PostgreSQL del Dev Container."""

import psycopg
import pytest

from src.db import create_task, get_database_url, init_db, list_tasks
from src.tasks import completion_rate


@pytest.fixture(autouse=True)
def clean_tasks_table() -> None:
    """Inicializa y limpia la tabla tasks antes de cada prueba de integración."""
    init_db()
    with psycopg.connect(get_database_url()) as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE tasks RESTART IDENTITY")


def test_database_connection_works() -> None:
    """Verifica que el contenedor app se conecta correctamente a PostgreSQL."""
    with psycopg.connect(get_database_url()) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            result = cur.fetchone()
    assert result == (1,)


def test_create_and_list_tasks() -> None:
    """Verifica inserción, normalización de título y lectura desde PostgreSQL."""
    created = create_task("  Configurar   Dev Container  ", done=True)
    create_task("Documentar pruebas", done=False)

    tasks = list_tasks()

    assert created["id"] == 1
    assert created["title"] == "Configurar Dev Container"
    assert len(tasks) == 2
    assert completion_rate(tasks) == 50.0


def test_create_task_rejects_empty_title() -> None:
    """Verifica que no se guarden tareas con título vacío."""
    with pytest.raises(ValueError):
        create_task("   ")
    assert list_tasks() == []
