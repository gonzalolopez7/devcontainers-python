# 3. Desarrollo Práctico (Parte 2): Dev Container, Linter y Pruebas

En esta segunda parte se detalla cómo la especificación de Dev Containers conecta Visual Studio Code con el entorno Docker definido previamente, cómo se estandarizan las herramientas de calidad (`ruff`) y cómo se ejecutan las pruebas unitarias y de integración con `pytest` contra PostgreSQL.

---

## 3.1 Configuración declarativa del editor (`.devcontainer/devcontainer.json`)

El archivo `.devcontainer/devcontainer.json` sigue la especificación abierta *Development Containers Specification* y declara cómo debe abrirse el proyecto dentro del contenedor:

```json
{
  "name": "Python 3.12 + PostgreSQL Dev Container",
  "dockerComposeFile": "docker-compose.yml",
  "service": "app",
  "workspaceFolder": "/workspace",
  "remoteUser": "vscode",
  "forwardPorts": ["db:5432"],
  "postCreateCommand": "python --version && ruff --version && pytest --version",
  "customizations": {
    "vscode": {
      "extensions": [
        "ms-python.python",
        "charliermarsh.ruff"
      ],
      "settings": {
        "python.defaultInterpreterPath": "/usr/local/bin/python",
        "python.testing.pytestEnabled": true,
        "python.testing.pytestArgs": ["tests"],
        "[python]": {
          "editor.defaultFormatter": "charliermarsh.ruff",
          "editor.formatOnSave": true,
          "editor.codeActionsOnSave": {
            "source.fixAll.ruff": "explicit",
            "source.organizeImports.ruff": "explicit"
          }
        }
      }
    }
  }
}
```

Desglose de propiedades principales:

* **`dockerComposeFile` y `service`:** indican que el ambiente se orquesta mediante `docker-compose.yml` y que el editor debe adjuntarse al contenedor `app` (mientras `db` corre en paralelo).
* **`workspaceFolder`:** ruta dentro del contenedor donde se monta el repositorio (`/workspace`).
* **`remoteUser`:** garantiza que la terminal integrada y las herramientas de VS Code operen como `vscode` y no como `root`.
* **`forwardPorts: ["db:5432"]`:** reenvía el puerto de PostgreSQL hacia la máquina anfitriona de forma controlada, permitiendo inspeccionar la base desde clientes externos si fuera necesario.
* **`postCreateCommand`:** comando ejecutado automáticamente una vez creado el contenedor para validar que el intérprete y las herramientas están disponibles.
* **`customizations.vscode`:** instala de forma automática y aislada dentro del contenedor las extensiones de Python (`ms-python.python`) y Ruff (`charliermarsh.ruff`), habilita el panel de pruebas de `pytest` y configura el formateo automático al guardar.

---

## 3.2 Ciclo de vida al abrir el Dev Container

El siguiente diagrama de secuencia resume qué ocurre internamente cuando un desarrollador ejecuta **`Dev Containers: Reopen in Container`** en VS Code:

```mermaid
sequenceDiagram
    actor Dev as Desarrollador
    participant VSC as VS Code (Host)
    participant DC as Docker Compose
    participant DB as Contenedor db (PostgreSQL)
    participant App as Contenedor app (Python 3.12)

    Dev->>VSC: Ejecuta "Reopen in Container"
    VSC->>DC: Lee .devcontainer/devcontainer.json y construye imagen
    DC->>DB: Inicia postgres:16-alpine
    DB-->>DC: Healthcheck pg_isready = healthy
    DC->>App: Inicia app (monta /workspace, usuario vscode)
    VSC->>App: Instala VS Code Server y extensiones (Python, Ruff)
    VSC->>App: Ejecuta postCreateCommand
    App-->>VSC: Entorno listo (terminal y editor conectados)
    Dev->>App: Ejecuta ruff check y pytest -v
    App->>DB: Consultas SQL de pruebas de integración
    DB-->>App: Resultados verificados
```

### Acción práctica 1: Abrir el proyecto dentro del Dev Container

1. Abrir la carpeta del repositorio en **Visual Studio Code** (con la extensión oficial **Dev Containers** instalada y Docker en ejecución).
2. Abrir la paleta de comandos (`Ctrl + Shift + P` en Windows/Linux o `Cmd + Shift + P` en macOS) y seleccionar:
   **`Dev Containers: Reopen in Container`**.
3. Esperar a que finalice la construcción inicial. El indicador inferior izquierdo de VS Code mostrará **`Dev Container: Python 3.12 + PostgreSQL Dev Container`**.
4. Abrir la terminal integrada de VS Code y confirmar el aislamiento del entorno:

```bash
whoami
which python
python --version
```

**Resultado esperado:** `vscode`, `/usr/local/bin/python` y `Python 3.12.x`, confirmando que se está ejecutando el intérprete Linux del contenedor y no uno local del sistema operativo anfitrión.

---

## 3.3 Análisis estático y formateo centralizado (`pyproject.toml` y `ruff`)

La configuración de calidad de código y pruebas se centraliza en el archivo estándar `pyproject.toml`:

```toml
[tool.ruff]
target-version = "py312"
line-length = 88

[tool.ruff.lint]
select = ["E", "F", "I"]

[tool.pytest.ini_options]
pythonpath = ["."]
testpaths = ["tests"]
```

* **`[tool.ruff]` y `[tool.ruff.lint]`:** configuran reglas de estilo PEP 8 (`E`), detección de errores lógicos frecuentes como variables o imports sin usar (`F`) y ordenamiento de importaciones (`I`), apuntando a Python 3.12.
* **`[tool.pytest.ini_options]`:** incluye la raíz del proyecto en `pythonpath` para resolver importaciones de `src` sin configuraciones manuales y restringe el descubrimiento de pruebas a la carpeta `tests/`.

### Acción práctica 2: Verificar linting y formateo con `ruff`

Dentro de la terminal integrada del Dev Container, ejecutar:

```bash
ruff check .
ruff format --check .
```

**Resultado esperado:** ambos comandos finalizan con código de salida `0` (`All checks passed!` y todos los archivos ya formateados).

**Experimento rápido de verificación:** si se agrega temporalmente un `import os` sin usar en `src/tasks.py` y se vuelve a ejecutar `ruff check .`, Ruff reportará inmediatamente el código de error `F401` (*imported but unused*). Al guardar el archivo en VS Code, la extensión de Ruff integrada en el Dev Container lo resalta y puede corregirlo automáticamente.

---

## 3.4 Aplicación de validación y pruebas unitarias vs. de integración

La aplicación de ejemplo cumple estrictamente el rol de validar la operatividad del entorno completo:

* **`src/tasks.py` (lógica pura):** implementa `normalize_title()` (limpieza de espacios y validación de títulos vacíos) y `completion_rate()` (porcentaje de tareas completadas).
* **`src/db.py` (persistencia en PostgreSQL):** utiliza `psycopg` v3 y la variable de entorno `DATABASE_URL` para crear la tabla `tasks` (`init_db()`), insertar tareas validando previamente el título (`create_task()`) y consultar registros (`list_tasks()`).

En consecuencia, la suite de `pytest` separa claramente dos niveles de prueba:

| Archivo | Tipo de prueba | Qué valida | Cantidad |
| :--- | :--- | :--- | :---: |
| `tests/test_tasks.py` | **Unitarias** | Lógica pura de `normalize_title` y `completion_rate` sin dependencias externas. | 4 |
| `tests/test_db.py` | **Integración** | Conectividad real `app -> db` (`SELECT 1`), inserción/lectura en PostgreSQL y manejo de errores sin ensuciar la base (usando una *fixture* con `TRUNCATE TABLE tasks RESTART IDENTITY`). | 3 |

### Acción práctica 3: Ejecutar la suite completa de pruebas

En la terminal integrada del Dev Container (o mediante Docker Compose), ejecutar:

```bash
pytest -v
```

**Resultado esperado:** los **7 tests** (4 unitarios y 3 de integración contra PostgreSQL) finalizan en estado `PASSED`:

![Ejecución exitosa de verificación, ruff y pytest dentro del Dev Container](test-exitoso.jpg)

*(Alternativamente, también puede verificarse sin abrir VS Code ejecutando `docker compose -f .devcontainer/docker-compose.yml up -d --build && docker compose -f .devcontainer/docker-compose.yml exec app pytest -v`).*

---

[← Anterior: 2. Arquitectura y Contenedores](02-arquitectura-y-contenedores.md) | [Índice](../README.md) | [Siguiente: 4. Beneficios y Buenas Prácticas →](04-beneficios-y-buenas-practicas.md)
