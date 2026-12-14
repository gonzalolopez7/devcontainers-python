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