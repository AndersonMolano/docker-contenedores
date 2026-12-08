
pipeline {
    agent any
    

    triggers {
        pollSCM('H/2 * * * *')
    }


    options {
        skipDefaultCheckout()
        disableConcurrentBuilds()
    }

    environment {
        COMPOSE_PROJECT_NAME = 'entrega2-jenkins-ci'
        POSTGRES_DB = 'notas_ci'
        POSTGRES_USER = 'notas_ci'
        POSTGRES_PASSWORD = credentials('postgres-password-ci')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build') {
            steps {
                sh '''
                    set -eu

                    docker compose build api db

                    SHORT_SHA=$(git rev-parse --short HEAD)
                    docker tag proyecto1-api:1.0 "proyecto1-api:${BUILD_NUMBER}-${SHORT_SHA}"

                    docker image ls proyecto1-api
                '''
            }
        }

        stage('Test') {
            steps {
                sh '''
                    set -eu

                    # Limpieza al finalizar: conserva los volumenes de PostgreSQL.
                    trap 'docker compose -f docker-compose.yml -f docker-compose.ci.yml down --remove-orphans' EXIT

                    # Levantar servicios sin publicar el puerto 5000 en el host.
                    docker compose -f docker-compose.yml -f docker-compose.ci.yml up -d --no-build

                    # Ejecutar pruebas dentro del contenedor de la API.
                    docker compose -f docker-compose.yml -f docker-compose.ci.yml exec -T api python - <<'PY'
import json
import time
from urllib.request import Request, urlopen
from uuid import uuid4

base_url = "http://127.0.0.1:5000"


def read_json(path, method="GET", payload=None):
    body = json.dumps(payload).encode("utf-8") if payload is not None else None

    request = Request(
        base_url + path,
        data=body,
        headers={"Content-Type": "application/json"},
        method=method,
    )

    with urlopen(request, timeout=5) as response:
        return json.load(response)


# Esperar a que la API y PostgreSQL estén disponibles.
for attempt in range(30):
    try:
        health = read_json("/health")

        if (
            health.get("api") == "ok"
            and health.get("base_de_datos") == "ok"
            and health.get("host_db") == "db"
        ):
            print("La API se comunica con PostgreSQL por el servicio db.")
            break

    except (OSError, ValueError):
        pass

    time.sleep(1)

else:
    raise SystemExit(
        "La API no confirmó la conexión con el servicio db."
    )


# Crear una nota de prueba.
text = f"Prueba de integracion Jenkins {uuid4()}"

created = read_json(
    "/notas",
    method="POST",
    payload={"texto": text}
)

note_id = created.get("id")

if note_id is None:
    raise SystemExit(
        "POST /notas no devolvió el ID de la nota creada."
    )


# Consultar las notas y verificar que la nota exista.
notes = read_json("/notas")

if not any(
    note.get("id") == note_id and note.get("texto") == text
    for note in notes
):
    raise SystemExit(
        "GET /notas no recuperó la nota creada."
    )

print(
    f"Prueba de integración exitosa: nota {note_id} guardada y recuperada."
)
PY
                '''
            }
        }
    }

    post {
        always {
            echo 'Finalizó el pipeline. La limpieza se ejecutó al terminar las pruebas.'
        }

        failure {
            echo 'El pipeline falló. Revisa la etapa marcada en rojo y la salida de consola.'
        }

        success {
            echo 'Pipeline exitoso: construcción y pruebas completadas.'
        }
    }
}
