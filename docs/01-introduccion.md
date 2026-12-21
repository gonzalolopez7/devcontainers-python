# 1. Introducción

## 1.1 Contexto y problemática

En el desarrollo profesional de software, configurar y mantener un ambiente de trabajo local consistente entre todos los integrantes de un equipo suele ser una fuente constante de fricción. El síntoma más conocido de esta problemática es el clásico *"en mi máquina funciona"*: un mismo código compila, pasa pruebas o se ejecuta correctamente en el equipo de un desarrollador, pero falla en el de un compañero o en un servidor de integración debido a diferencias de versiones, dependencias, variables de entorno, sistema operativo o servicios auxiliares como bases de datos.

En términos de Ingeniería de Software, Fred Brooks (1987) distinguió entre la **complejidad esencial** (propia del dominio del problema a resolver) y la **complejidad accidental** (dificultades introducidas por las herramientas, el entorno y los procesos de producción). Instalar manualmente versiones específicas de Python, resolver conflictos de librerías nativas, levantar y configurar PostgreSQL en distintos sistemas operativos (Windows, macOS, Linux) y alinear extensiones del editor son ejemplos directos de complejidad accidental que consumen tiempo valioso sin aportar valor funcional al producto.

A medida que los equipos crecen o incorporan nuevos integrantes, esta fricción se amplifica: los instructivos escritos en documentos estáticos ("instalar versión X, luego configurar Y") quedan desactualizados rápidamente y se genera una deuda técnica relacionada a la gestión de configuración.

## 1.2 Encuadre en la Ingeniería de Software

El uso de ambientes de desarrollo declarativos y contenedorizados se vincula directamente con varias áreas fundamentales de la Ingeniería de Software:

* **Gestión de la Configuración de Software (SCM):** controlar la configuración no implica únicamente versionar el código fuente, sino también los artefactos necesarios para construir y ejecutar el software de forma repetible. Versionar la definición del ambiente de desarrollo dentro del mismo repositorio Git extiende el control de versiones al entorno completo.
* **Construcción y Calidad de Software:** al empaquetar herramientas de análisis estático (*linters*), formateadores y *frameworks* de pruebas dentro del entorno estándar, las reglas de calidad dejan de depender de la configuración individual de cada desarrollador.
* **Mantenimiento y Evolución:** permite retomar proyectos antiguos o alternar entre múltiples repositorios con versiones incompatibles de intérpretes y servicios sin contaminar el sistema operativo local.

## 1.3 ¿Qué son los Dev Containers y quiénes los impulsan?

Un **Dev Container** (*Development Container*) es un contenedor diseñado específicamente para funcionar como un entorno de desarrollo completo, aislado y reproducible. A diferencia de usar contenedores únicamente para desplegar aplicaciones en producción o para levantar una base de datos auxiliar, el enfoque de Dev Containers ejecuta el intérprete, las dependencias, las herramientas de línea de comandos y el servidor del editor **dentro del propio contenedor**.

Esta práctica se apoya en dos pilares históricos y tecnológicos:

1. **Contenedores Linux y Docker:** popularizados a partir de 2013 por Docker, que hicieron accesible el aislamiento a nivel de sistema operativo mediante *namespaces* y *cgroups*, junto con imágenes inmutables construidas por capas.
2. **La Especificación Abierta de Contenedores de Desarrollo (`containers.dev`):** impulsada originalmente por Microsoft para Visual Studio Code y GitHub Codespaces, y posteriormente abierta como una especificación comunitaria gobernada bajo la iniciativa *Development Containers Specification*. Esta especificación define el formato estándar del archivo `devcontainer.json` para que distintos editores, herramientas CLI y plataformas en la nube puedan interpretar y levantar el mismo ambiente de desarrollo.

## 1.4 Propósito y preguntas guía de este trabajo

El objetivo de este trabajo práctico es demostrar, de manera incremental y 100% reproducible, cómo diseñar y utilizar un **Dev Container** basado en Docker, Docker Compose y Python 3.12 conectado a PostgreSQL, respondiendo a tres preguntas centrales:

1. ¿Cómo resuelven los *Dev Containers* las inconsistencias de entorno entre distintos sistemas operativos y configuraciones locales?
2. ¿De qué manera se reduce la complejidad accidental si se trata al ambiente de desarrollo como código versionado?
3. ¿Qué ventajas concretas ofrece este enfoque frente a los entornos virtuales tradicionales de Python (`venv`) y qué consideraciones de rendimiento, tamaño de imágenes y seguridad deben evaluarse antes de adoptarlo?

---

[Índice](../README.md) | [Siguiente: 2. Arquitectura y Contenedores →](02-arquitectura-y-contenedores.md)
