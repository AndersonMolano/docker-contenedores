# Sugerencias para la solución de problemas

Problemas que ocurrieron de verdad al montar el proyecto de Docker (5 de noviembre de 2026), cada uno con su causa, la solución aplicada, cómo prevenirlo y la evidencia (salida real de la terminal).

| # | Problema | Causa raíz | Prevención |
|--|--------------|--------------|--------------|
| 1 | `git add` falla con `pathspec ... did not match` | `git init` ejecutado en la carpeta equivocada | Comprobar la carpeta antes de `git init` |
| 2 | `Expand-Archive` no encuentra el .zip | El archivo no estaba en la carpeta donde se buscó | Verificar con `dir` que el archivo existe |
| 3 | `fatal: not a git repository` en la carpeta del proyecto | No había repositorio Git dentro de la carpeta del proyecto | `git status` como primer comando |
| 4 | PostgreSQL no arranca y Compose no levanta la API | Falta el archivo `.env` (está ignorado por Git a propósito) | `.env.example` versionado y paso documentado en el README |
| 5 | `curl.exe` con JSON devuelve `Falta el campo 'texto'` | PowerShell 5.1 rompe las comillas dobles del JSON | `Invoke-RestMethod` o pruebas escritas en Python |

## Problema 1. `git init` en la carpeta equivocada

**Qué pasó.** Al preparar el primer commit, Git no encontró los archivos del proyecto.

**Causa.** La terminal estaba en `C:\Users\ander\Downloads`, no en la carpeta del proyecto. El `git init` creó un repositorio vacío ahí, donde no existían `.gitignore`, `.env.example` ni `README.md`.

**Solución.** Se borró la carpeta `.git` de Downloads (nunca tuvo commits) con `Remove-Item -Recurse -Force .git`, se entró a la carpeta del proyecto y se ejecutó `git init -b main` allí.

**Prevención.** Antes de `git init` ejecutar `pwd` y `dir -Force` para ver dónde se está y qué hay. Después, `git rev-parse --show-toplevel` confirma cuál es la raíz del repositorio. Abrir la terminal desde VS Code, dentro de la carpeta del proyecto, evita el error.

**Evidencia.**

```
PS C:\Users\ander\Downloads> git init -b main
Initialized empty Git repository in C:/Users/ander/Downloads/.git/
PS C:\Users\ander\Downloads> git add .gitignore .env.example README.md
fatal: pathspec '.gitignore' did not match any files
```

## Problema 2. No se encuentra el archivo .zip

**Qué pasó.** El comando para descomprimir el proyecto falló dos veces seguidas.

**Causa.** El archivo `docker-dos-contenedores.zip` no estaba en la carpeta Downloads: la descarga no se guardó ahí o se guardó con otro nombre. Por eso tampoco existía la carpeta del proyecto.

**Solución.** Se dejó de depender del .zip y se crearon los archivos directamente en la carpeta de trabajo con un script de PowerShell que escribe cada archivo.

**Prevención.** Antes de extraer, comprobar con `dir *.zip` que el archivo existe y en qué carpeta quedó. Compartir el código con el repositorio de GitHub (`git clone`) en lugar de enviar archivos comprimidos.

**Evidencia.**

```
PS C:\Users\ander\Downloads> Expand-Archive .\docker-dos-contenedores.zip -DestinationPath .
Expand-Archive : La ruta de acceso ".\docker-dos-contenedores.zip" no existe o no es una ruta de acceso válida del sistema de archivos.
PS C:\Users\ander\Downloads> cd .\docker-dos-contenedores
cd : No se encuentra la ruta de acceso 'C:\Users\ander\Downloads\docker-dos-contenedores' porque no existe.
```

## Problema 3. `fatal: not a git repository` dentro del proyecto

**Qué pasó.** Con los archivos ya en `C:\p_wk1\TAREA\docker-contenedores`, los comandos de Git fallaban.

**Causa.** No había un repositorio Git dentro de la carpeta del proyecto ni en ninguna carpeta superior: el `git init` anterior se había hecho en otra ubicación y el proyecto quedó en una subcarpeta.

**Solución.** Dentro de la carpeta del proyecto se ejecutó `git init -b main` y se vinculó el repositorio remoto con `git remote add origin <URL>`, comprobándolo con `git remote -v`.

**Prevención.** Hacer de `git status` el primer comando en cualquier carpeta nueva. Si responde `not a git repository`, se sabe de inmediato que falta el `git init` o que se está en la carpeta equivocada.

**Evidencia.**

```
PS C:\p_wk1\TAREA\docker-contenedores> git rev-parse --show-toplevel
fatal: not a git repository (or any of the parent directories): .git
PS C:\p_wk1\TAREA\docker-contenedores> git add .gitignore .env.example README.md
fatal: not a git repository (or any of the parent directories): .git
```

## Problema 4. Falta el archivo `.env`: PostgreSQL no arranca

**Qué pasó.** Al ejecutar `docker compose up --build` la imagen de la API se construyó bien, pero el contenedor de la base de datos se detuvo con error y Compose no levantó la API.

**Causa.** El archivo `.env` está en `.gitignore` a propósito, porque guarda las contraseñas y no debe subirse al repositorio. En una carpeta nueva no existe, así que Compose reemplazó `POSTGRES_DB`, `POSTGRES_USER` y `POSTGRES_PASSWORD` por texto vacío. PostgreSQL se niega a iniciar sin contraseña, y como la API depende de que la base de datos esté saludable (`depends_on` con `service_healthy`), tampoco arrancó.

**Solución.** Se copió la plantilla con `copy .env.example .env`, se limpió lo que había quedado a medias con `docker compose down -v` y se volvió a ejecutar `docker compose up --build`. Los dos contenedores quedaron en funcionamiento.

**Prevención.** El repositorio incluye `.env.example` y el README indica copiarlo como segundo paso. El pipeline de CI ejecuta `cp .env.example .env` antes de construir, por lo que no vuelve a ocurrir allí. Una mejora posible es usar `${POSTGRES_PASSWORD:?Falta definir POSTGRES_PASSWORD en .env}` en el compose, para que el mensaje de error diga exactamente qué falta.

**Evidencia.**

```
time="2026-11-05T20:03:17-05:00" level=warning msg="The \"POSTGRES_PASSWORD\" variable is not set. Defaulting to a blank string."
proyecto1_db  | Error: Database is uninitialized and superuser password is not specified.
proyecto1_db  |        You must specify POSTGRES_PASSWORD to a non-empty value for the
proyecto1_db  |        superuser. For example, "-e POSTGRES_PASSWORD=password" on "docker run".
proyecto1_db exited with code 1
Container proyecto1_db Error dependency db failed to start
dependency failed to start: container proyecto1_db exited (1)
```

## Problema 5. El JSON llega roto desde `curl.exe` en PowerShell

**Qué pasó.** El POST a `/notas` respondió que faltaba el campo `texto`, aunque el comando lo incluía, y además aparecieron errores de `curl` sobre URLs y hosts.

**Causa.** En Windows PowerShell 5.1, las comillas dobles escapadas con `\"` no se pasan intactas a `curl.exe`. El JSON llegó a la API sin las comillas, y `curl` interpretó las palabras de `hola desde docker` como direcciones (`Could not resolve host: desde`). No era un fallo de Docker ni de la API.

**Solución.** Se envió la petición con `Invoke-RestMethod` y el JSON entre comillas simples. La API respondió `id 2` y la lectura posterior con `GET /notas` devolvió las dos notas.

**Prevención.** El comando correcto para PowerShell quedó documentado en `Pruebas_Docker.md` (pruebas P05 a P07). Además, la prueba automática `tests/smoke_test.py` hace el POST y el GET desde Python, sin pasar por el entrecomillado de ninguna terminal, y el pipeline la ejecuta en cada push.

**Evidencia.**

```
PS C:\p_wk1\TAREA\docker-contenedores> curl.exe -X POST http://localhost:5000/notas -H "Content-Type: application/json" -d "{\"texto\":\"hola desde docker\"}"
{"error":"Falta el campo 'texto'"}
curl: (3) URL rejected: Port number was not a decimal number between 0 and 65535
curl: (6) Could not resolve host: desde
curl: (3) URL rejected: Bad hostname

PS C:\p_wk1\TAREA\docker-contenedores> Invoke-RestMethod -Method Post -Uri http://localhost:5000/notas -ContentType "application/json" -Body '{"texto":"segunda nota"}'
id texto
-- -----
 2 segunda nota
```
