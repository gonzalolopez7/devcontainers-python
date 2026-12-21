# 2. Desarrollo Práctico (Parte 1): Arquitectura y Contenedores

En esta primera parte del desarrollo práctico se presentan los conceptos fundamentales de contenedorización aplicados al entorno de desarrollo, la arquitectura general del proyecto y la configuración de `.dockerignore`, `Dockerfile`, `.env.example` y `docker-compose.yml`. Cada sección incluye una **acción práctica reproducible** para verificar el funcionamiento real en tu equipo.

> **Requisito único:** tener un motor compatible con Docker (Docker Desktop, Docker Engine u OrbStack) en ejecución. No es necesario tener Python 3.12 ni PostgreSQL instalados localmente.

---

## 2.1 Conceptos y componentes clave

Antes de inspeccionar los archivos, conviene precisar los componentes que intervienen:

* **Imagen de contenedor:** plantilla inmutable de solo lectura compuesta por capas (*layers*) del sistema de archivos que incluye el sistema operativo base, el intérprete y las dependencias.
* **Contenedor:** instancia en ejecución de una imagen, con su propio espacio de procesos, red y sistema de archivos aislado.
* **Caché de capas (*Layer Caching*):** mecanismo por el cual Docker reutiliza capas sin cambios entre compilaciones sucesivas. Si las dependencias (`requirements.txt`) se instalan antes de montar o copiar el código fuente, modificar archivos `.py` no obliga a reinstalar paquetes.
* **Montaje de volúmenes (*Bind Mount* y *Named Volume*):**
  * Un *bind mount* sincroniza el código fuente de la máquina anfitriona con el directorio `/workspace` dentro del contenedor.
  * Un *named volume* (`postgres_data`) persiste los datos de PostgreSQL aunque el contenedor se reinicie.
* **Usuario no-root (`vscode`):** práctica de seguridad que evita ejecutar procesos y crear archivos con privilegios de administrador (`root`) dentro del contenedor.
* **Healthcheck:** comprobación periódica que verifica si un servicio (en este caso PostgreSQL) está realmente listo para aceptar conexiones, y no simplemente iniciado como proceso.

---

## 2.2 Arquitectura del entorno de desarrollo

El entorno está compuesto por dos contenedores orquestados por Docker Compose dentro de una misma red privada (`devcontainer_default`), vinculados al editor local mediante el protocolo de Dev Containers:

```mermaid
flowchart LR
    subgraph Host["Máquina Anfitriona (Windows / macOS / Linux)"]
        VSCode["VS Code (UI local)"]
        Repo["Código fuente local (Git repo)"]
    end

    subgraph Docker["Motor Docker (red interna: devcontainer_default)"]
        subgraph App["Contenedor app (python:3.12-slim)"]
            Py["Python 3.12 + psycopg"]
            Tools["ruff + pytest"]
            User["Usuario no-root: vscode"]
            WS["/workspace"]
        end

        subgraph DB["Contenedor db (postgres:16-alpine)"]
            PG["PostgreSQL 16 (puerto 5432)"]
            HC["Healthcheck: pg_isready"]
            Vol[("Volumen: postgres_data")]
        end
    end

    VSCode <-->|"Dev Containers (remote server)"| App
    Repo <-->|"Bind mount (.. -> /workspace)"| WS
    App -->|"TCP db:5432 (DATABASE_URL)"| PG
    PG --- Vol
```

### Acción práctica 1: Verificar la estructura inicial del repositorio

Desde la raíz del repositorio clonado, comprobar que Docker responde y visualizar los archivos de configuración del entorno:

```bash
docker version --format "Client: {{.Client.Version}} | Server: {{.Server.Version}}"
ls -la .devcontainer/
```

**Resultado esperado:** Docker informa la versión de cliente y servidor sin errores, y dentro de `.devcontainer/` se listan `Dockerfile`, `docker-compose.yml` y `devcontainer.json`.

---

## 2.3 Optimización del contexto de build (`.dockerignore`)

El archivo `.dockerignore` en la raíz del proyecto excluye archivos y carpetas locales que no deben enviarse al demonio de Docker durante el `build`:

```dockerignore
.git
.gitignore
__pycache__
*.py[cod]
.venv
venv
.pytest_cache
.ruff_cache
.env
.env.local
.DS_Store
Thumbs.db
```

Esto reduce el tamaño del contexto enviado a Docker, evita invalidaciones innecesarias de caché y previene que archivos sensibles como `.env` se filtren accidentalmente dentro de la imagen.

---

## 2.4 Definición de la imagen de desarrollo (`.devcontainer/Dockerfile`)

El archivo `.devcontainer/Dockerfile` define de manera declarativa el ambiente base de Python:

```dockerfile
FROM python:3.12-slim

# Evita archivos .pyc innecesarios y asegura que los logs salgan en tiempo real
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Instala únicamente git (necesario dentro del Dev Container) y limpia la caché de apt
RUN apt-get update \
    && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

# Crea un usuario no-root (estándar en Dev Containers por seguridad)
RUN groupadd --gid 1000 vscode \
    && useradd --uid 1000 --gid 1000 -m -s /bin/bash vscode

# Instala dependencias de Python antes de montar el código (aprovecha el caché de capas)
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
    && rm /tmp/requirements.txt

# Directorio de trabajo y permisos para el usuario no-root
WORKDIR /workspace
RUN chown vscode:vscode /workspace

USER vscode
```

Decisiones técnicas aplicadas:

1. **Imagen base `python:3.12-slim`:** reduce considerablemente el peso respecto a la imagen completa `python:3.12`, manteniendo compatibilidad con *wheels* precompilados de Linux (`glibc`).
2. **Limpieza en la misma capa:** `--no-install-recommends` y `rm -rf /var/lib/apt/lists/*` se ejecutan en un único `RUN` para no retener metadatos temporales en capas intermedias.
3. **Versiones fijadas y sin caché de `pip`:** `requirements.txt` fija versiones exactas (`psycopg[binary]==3.2.3`, `pytest==8.3.4`, `ruff==0.8.4`) y `--no-cache-dir` evita almacenar los archivos descargados dentro de la imagen.
4. **Usuario `vscode` (UID 1000):** evita trabajar como `root` dentro del contenedor.

### Acción práctica 2: Construir la imagen y verificar tamaño y caché de capas

Ejecutar dos veces seguidas la construcción de la imagen desde la raíz del proyecto:

```bash
docker build -f .devcontainer/Dockerfile -t is2-dev-check .
docker build -f .devcontainer/Dockerfile -t is2-dev-check .
docker images is2-dev-check
```

**Resultado esperado:**
* En la primera ejecución se descargan las capas base y se instalan `git` y las dependencias de `requirements.txt`.
* En la segunda ejecución todos los pasos aparecen como `CACHED` y finaliza en menos de 1 segundo.
* `docker images is2-dev-check` muestra una imagen compacta (alrededor de 200–250 MB, frente a >1 GB de una imagen estándar sin optimizar).

*(Opcional: para limpiar la imagen de prueba luego, ejecutar `docker rmi is2-dev-check`).*

---

## 2.5 Orquestación multi-contenedor (`.env.example` y `docker-compose.yml`)

Para emular un escenario realista de desarrollo, la aplicación en Python se conecta a una base de datos PostgreSQL ejecutándose en un contenedor separado.

En la raíz del repositorio se incluye `.env.example` como documentación de las variables esperadas (mientras que `.env` permanece excluido en `.gitignore`):

```env
POSTGRES_USER=devuser
POSTGRES_PASSWORD=devpass
POSTGRES_DB=tasks_db
DATABASE_URL=postgresql://devuser:devpass@db:5432/tasks_db
```

El archivo `.devcontainer/docker-compose.yml` declara ambos servicios:

```yaml
services:
  app:
    build:
      context: ..
      dockerfile: .devcontainer/Dockerfile
    volumes:
      - ..:/workspace:cached
    command: sleep infinity
    environment:
      DATABASE_URL: postgresql://${POSTGRES_USER:-devuser}:${POSTGRES_PASSWORD:-devpass}@db:5432/${POSTGRES_DB:-tasks_db}
    depends_on:
      db:
        condition: service_healthy

  db:
    image: postgres:16-alpine
    restart: unless-stopped
    environment:
      POSTGRES_USER: ${POSTGRES_USER:-devuser}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-devpass}
      POSTGRES_DB: ${POSTGRES_DB:-tasks_db}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER:-devuser} -d ${POSTGRES_DB:-tasks_db}"]
      interval: 5s
      timeout: 5s
      retries: 5

volumes:
  postgres_data:
```

Aspectos clave de esta configuración:

* **`command: sleep infinity`:** mantiene vivo el contenedor `app` sin necesidad de levantar un servidor web permanente, permitiendo que VS Code o `docker compose exec` se conecten a él en cualquier momento.
* **Valores por defecto (`${VAR:-default}`):** garantizan que cualquier lector pueda levantar el entorno sin crear manualmente archivos `.env`, pero permitiendo sobreescribir las variables si lo desea.
* **Resolución DNS interna (`@db:5432`):** dentro de la red de Docker Compose, el servicio `app` alcanza a PostgreSQL usando directamente el nombre del servicio `db` como *hostname*.
* **`healthcheck` + `condition: service_healthy`:** asegura que `app` espere hasta que `pg_isready` confirme que PostgreSQL acepta conexiones reales.

### Acción práctica 3: Levantar los servicios y verificar el `healthcheck`

Desde la raíz del proyecto, iniciar ambos contenedores en segundo plano y comprobar su estado y conectividad:

```bash
docker compose -f .devcontainer/docker-compose.yml up -d --build
docker compose -f .devcontainer/docker-compose.yml ps
docker compose -f .devcontainer/docker-compose.yml exec app whoami
docker compose -f .devcontainer/docker-compose.yml exec app python --version
```

**Resultado esperado:**
* `docker compose ps` muestra el servicio `db` en estado `Up (healthy)` y el servicio `app` en estado `Up`.
* `whoami` devuelve `vscode`.
* `python --version` devuelve `Python 3.12.x`.

Para detener los servicios al finalizar esta prueba:

```bash
docker compose -f .devcontainer/docker-compose.yml down
```

---

[← Anterior: 1. Introducción](01-introduccion.md) | [Índice](../README.md) | [Siguiente: 3. Dev Container y Pruebas →](03-devcontainer-y-pruebas.md)
