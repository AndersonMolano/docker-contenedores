#!/usr/bin/env python3
"""Prueba de humo: comprueba que la API (contenedor 1) y PostgreSQL (contenedor 2)
se comunican de verdad, con una operacion de ida y vuelta.

Uso (con los contenedores arriba):
    python tests/smoke_test.py
    API_URL=http://localhost:5001 python tests/smoke_test.py     (otro puerto)

Sale con codigo 0 si todo pasa y 1 si algo falla, para que el pipeline de CI
quede en verde o en rojo segun el resultado. Solo usa la libreria estandar.
"""
import json
import os
import sys
import time
import urllib.request
import uuid

PUERTO = os.environ.get("API_PORT", "5000")
API_URL = os.environ.get("API_URL", f"http://localhost:{PUERTO}").rstrip("/")
TIMEOUT = int(os.environ.get("SMOKE_TIMEOUT", "90"))  # segundos esperando a la API


def ok(mensaje):
    print(f"OK    {mensaje}", flush=True)


def fallar(mensaje):
    print(f"FALLO {mensaje}", flush=True)
    sys.exit(1)


def pedir(metodo, ruta, cuerpo=None):
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    peticion = urllib.request.Request(
        API_URL + ruta, data=datos, method=metodo,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(peticion, timeout=10) as respuesta:
        return respuesta.status, json.loads(respuesta.read().decode())


def esperar_health():
    """La API tarda unos segundos en arrancar: reintenta hasta TIMEOUT."""
    limite = time.time() + TIMEOUT
    ultimo_error = None
    while time.time() < limite:
        try:
            return pedir("GET", "/health")
        except Exception as error:  # conexion rechazada, 500 mientras arranca la BD, etc.
            ultimo_error = error
            time.sleep(2)
    fallar(f"GET /health no respondio bien en {TIMEOUT} s (ultimo error: {ultimo_error})")


def main():
    print(f"Probando {API_URL}", flush=True)

    # 1. Comunicacion API -> BD, por NOMBRE DEL SERVICIO (no localhost ni IP fija)
    estado, salud = esperar_health()
    if estado != 200 or salud.get("api") != "ok":
        fallar(f"/health devolvio estado {estado}: {salud}")
    if salud.get("base_de_datos") != "ok":
        fallar(f"la API no llega a la base de datos: {salud}")
    if salud.get("host_db") != "db":
        fallar(f"la API debe usar el nombre del servicio 'db', usa: {salud.get('host_db')!r}")
    ok(f"GET /health -> API y base de datos ok (host_db={salud['host_db']})")

    # 2. Ida: la API ESCRIBE una nota unica en la BD
    texto = f"prueba CI {uuid.uuid4().hex[:8]}"
    estado, creada = pedir("POST", "/notas", {"texto": texto})
    if estado != 201 or not isinstance(creada.get("id"), int):
        fallar(f"POST /notas devolvio estado {estado}: {creada}")
    ok(f"POST /notas -> nota guardada con id={creada['id']}")

    # 3. Vuelta: la API LEE esa misma nota desde la BD
    estado, notas = pedir("GET", "/notas")
    if estado != 200 or not any(n.get("id") == creada["id"] and n.get("texto") == texto for n in notas):
        fallar(f"GET /notas no devolvio la nota guardada ({texto!r})")
    ok(f"GET /notas -> la nota {creada['id']} se leyo de vuelta")

    print("Todas las pruebas pasaron", flush=True)


if __name__ == "__main__":
    main()
