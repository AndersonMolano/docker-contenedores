# Changelog

Todos los cambios notables de este proyecto se documentan en este archivo.
El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y el
versionado semántico ([SemVer](https://semver.org/lang/es/)).

Repositorio: <https://github.com/AndersonMolano/docker-contenedores>

## [1.0.0] - 2026-12-08

Avances Entrega final: plataforma integrada con contenedores, Jenkins y dos servicios
de integración continua en la nube, con historial de cambios, problemas,
responsabilidades y evidencias consolidadas.

### Added

- Pruebas end to end flujo integración continua con `Jenkinsfile` a `main` con disparo automático por `pollSCM`
  cada dos minutos.
- `CHANGELOG.md` con versionado.

### Changed

- El entorno de Jenkins se puede reproducir con
  `docker compose -f jenkins/docker-compose.yml up -d --build`.
- La prueba de humo se ejecuta dentro del contenedor `api`, sin depender de
  Python instalado en el host de Jenkins.
- Jenkins etiqueta la imagen de la API con el número de build y el SHA corto del
  commit (`proyecto1-api:<build>-<sha>`), de modo que cada imagen se puede
  rastrear hasta la ejecución y el cambio que la originó.

### Fixed

- Se restauró `Flask==3.0.3` después del fallo controlado que usó una versión
  inexistente (`Flask==3.0.4`).
- Se documentaron los problemas de `.env`, `localhost` frente a `db`, JSON en
  PowerShell, TLS de Docker-in-Docker y límites de versión de Flask.

### Evidence

- Jenkins: build automático con etapas Checkout, Build y Test; la consola del
  build muestra la imagen `proyecto1-api:<build>-<sha>` junto a la base `1.0`.
- GitHub Actions: 42 ejecuciones registradas, fallo controlado #22/#23 y
  corrección #24/#25/#26.
- CircleCI: pipeline y publicación de imagen en Docker Hub.
- Tags y releases: <https://github.com/AndersonMolano/docker-contenedores/tags>

## [0.3.0] - 2026-12-04

Preparación de la Entrega 3: pruebas de humo y demostración de fallo/corrección
en GitHub Actions.

### Added

- `tests/smoke_test.py`: verifica `/health`, escribe una nota con `POST /notas`,
  la recupera con `GET /notas` y falla con código distinto de cero si algo no
  coincide.
- `workflow_dispatch` para lanzar el workflow manualmente desde GitHub Actions.
- `documentation/SOLUCION_DE_PROBLEMAS.md` con los primeros casos documentados.

### Fixed

- Fallo controlado del pipeline al solicitar `Flask==3.0.4` (versión
  inexistente); se corrigió con `Flask==3.0.3`.

### Commits

- `184f81b` — prueba de humo API-BD y lanzamiento manual del workflow.
- `ff4a8cb` — versión inexistente de Flask para provocar el fallo.
- `b7e753a` — restauración de `Flask==3.0.3`.
- `5841229` — merge del Pull Request #5.

## [0.2.0] - 2026-11-21

Entrega 2: integración de Jenkins como gestor de integración continua.

### Added

- `Jenkinsfile` con etapas Checkout, Build y Test.
- `jenkins/Dockerfile` con Docker CLI, Buildx y Docker Compose sobre
  `jenkins/jenkins:2.591-jdk21`.
- Pipeline `Entrega2-Docker-CI` con Poll SCM, credencial
  `postgres-password-ci` y prueba de escritura/lectura contra PostgreSQL.
- Evidencias de builds #1, #2, #4 (fallo controlado) y #5 (recuperación).

### Commits

- `e769faa` — primer Jenkinsfile.
- `ff80327` — versión funcional del Jenkinsfile y Dockerfile de Jenkins.

## [0.1.0] - 2026-11-08

Entrega 1: dos contenedores Docker comunicados.

### Added

- API REST en Flask (`api/`) con dashboard interactivo de ventas.
- PostgreSQL 16 como segundo contenedor, con volumen `datos_postgres`.
- Red propia `red_proyecto` y comunicación por el nombre de servicio `db`.
- `docker-compose.yml`, `.env.example`, `.gitignore`, `.dockerignore`,
  `healthcheck` y `depends_on` con `service_healthy`.
- Workflow de GitHub Actions que construye, levanta y prueba la comunicación
  API-BD en cada push y pull request.
- `Pruebas_Docker.md` con diez verificaciones y capturas de evidencia.
- Pull Requests #1 a #4 y merges `cf5d318`, `35f887f`, `d94ca2a`.

### Commits

- `cf5d318` — merge del Pull Request #2 (documentación y pruebas Docker).
- `35f887f` — merge del Pull Request #3 (evidencias en README).
- `d94ca2a` — merge del Pull Request #4 (dashboard interactivo).
