# Dev Containers: Ambientes de desarrollo reproducibles con Docker y Python

Trabajo Final de **Ingeniería de Software II** — Año 2026  
Departamento de Ciencias de la Computación — FACET — Universidad Nacional de Tucumán (UNT)

## Integrantes

- Girbau Alfaro, Santiago Luis
- Lopez, Gonzalo Sebastian

## Descripción

Este repositorio contiene el desarrollo práctico y la documentación técnica sobre el uso de **Dev Containers** con Docker y la especificación abierta de contenedores de desarrollo, aplicados a un proyecto base en Python 3.12 conectado a una base de datos PostgreSQL.

El objetivo es demostrar paso a paso cómo construir un entorno de desarrollo aislado, estandarizado y completamente reproducible, junto con su análisis teórico, beneficios, desafíos y buenas prácticas de Ingeniería de Software.

## Estructura del repositorio

- `src/`: código de la app (`tasks.py` con la lógica de tareas y `db.py` para la conexión a PostgreSQL).
- `tests/`: tests unitarios (`test_tasks.py`) y de integración contra la base de datos (`test_db.py`).
- `docs/`: documentación y capturas del proyecto.
- `.devcontainer/`: archivos de Docker y configuración del Dev Container (`Dockerfile`, `docker-compose.yml`, `devcontainer.json`).
- `requirements.txt` y `pyproject.toml`: dependencias de Python y configuración de `ruff` y `pytest`.
- `.env.example`: ejemplo de variables de entorno para PostgreSQL.

## Cómo correrlo

Solo hace falta tener Docker corriendo (no hace falta instalar Python 3.12 ni PostgreSQL en la PC).

### Desde VS Code

1. Abrir la carpeta del repo en VS Code (con la extensión **Dev Containers** instalada).
2. Abrir la paleta de comandos (`Ctrl + Shift + P`) y correr `Dev Containers: Reopen in Container`.
3. Una vez levantado el contenedor, abrir la terminal integrada y correr:

```bash
whoami && python --version && ruff check . && pytest -v
```

Si todo salió bien debería verse algo así (usuario `vscode`, Python 3.12 y los 7 tests en verde):

![Test Exitoso](docs/Test%20Exitoso.jpg)

### Desde la terminal con Docker Compose

Si querés correrlo sin abrir VS Code, desde la raíz del repo:

```bash
docker compose -f .devcontainer/docker-compose.yml up -d --build
docker compose -f .devcontainer/docker-compose.yml exec app ruff check .
docker compose -f .devcontainer/docker-compose.yml exec app pytest -v
```

Para apagar los contenedores al terminar:

```bash
docker compose -f .devcontainer/docker-compose.yml down
```

## Convención de commits

Para mantener un historial claro y ordenado, utilizamos prefijos basados en *Conventional Commits*:

- `feat:` nueva funcionalidad o incorporación relevante.
- `docs:` cambios en documentación (README, guías, informes).
- `chore:` tareas de mantenimiento, configuración o estructura del repositorio.
- `test:` incorporación o modificación de pruebas.
- `fix:` corrección de errores o fallos.

