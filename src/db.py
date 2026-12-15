"""Módulo de acceso a datos en PostgreSQL para gestión de tareas."""

import os

import psycopg

from src.tasks import normalize_title

DEFAULT_DATABASE_URL = "postgresql://devuser:devpass@db:5432/tasks_db"


def get_database_url() -> str:
    """Obtiene la URL de conexión desde la variable de entorno DATABASE_URL."""
    return os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)


def init_db(database_url: str | None = None) -> None:
    """Crea la tabla de tareas si todavía no existe."""
    url = database_url or get_database_url()
    with psycopg.connect(url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL,
                    done BOOLEAN NOT NULL DEFAULT FALSE
                )
                """
            )


def create_task(
    title: str, done: bool = False, database_url: str | None = None
) -> dict[str, object]:
    """Normaliza el título, inserta una tarea en PostgreSQL y la devuelve."""
    clean_title = normalize_title(title)
    url = database_url or get_database_url()
    with psycopg.connect(url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO tasks (title, done) VALUES (%s, %s) "
                "RETURNING id, title, done",
                (clean_title, done),
            )
            row = cur.fetchone()
    return {"id": row[0], "title": row[1], "done": row[2]}


def list_tasks(database_url: str | None = None) -> list[dict[str, object]]:
    """Devuelve todas las tareas almacenadas ordenadas por id."""
    url = database_url or get_database_url()
    with psycopg.connect(url) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, title, done FROM tasks ORDER BY id")
            rows = cur.fetchall()
    return [{"id": row[0], "title": row[1], "done": row[2]} for row in rows]
