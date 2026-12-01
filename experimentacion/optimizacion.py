"""Mide exclusivamente el cambio entre las dos versiones de programación dinámica."""
import argparse
import csv
import gc
import json
import statistics
import tempfile
import tracemalloc
import uuid
from pathlib import Path
from time import perf_counter_ns

from agente.agente_reglas import huella
from algoritmos.programacion_dinamica import programacion_dinamica
from algoritmos.programacion_dinamica_optimizada import programacion_dinamica_optimizada
from sostenibilidad.sostenibilidad import detectar_hardware_real

VERSIONES = (programacion_dinamica, programacion_dinamica_optimizada)
CASO_NORMAL = ([2, 3, 4, 5], [30, 40, 50, 60], 5)
CASO_LIMITE = ([2, 3, 4, 5], [30, 40, 50, 60], 0)
RUTA_OPTIMIZACION = Path(__file__).resolve().parents[1] / "resultados" / "optimizacion.csv"


def casos():
    yield "normal", *CASO_NORMAL, 70
    yield "limite", *CASO_LIMITE, 0
    for n in (8, 16, 32, 64, 128):
        pesos = [1 + i % 7 for i in range(n)]
        valores = [3 + (11 * i) % 37 for i in range(n)]
        factibles = [i for i in range(n) if i % 4 != 3]
        capacidad = 3 * sum(pesos[i] for i in factibles)
        for i in range(3, n, 4):
            pesos[i] = capacidad + 1
        # Todos los factibles caben juntos y tienen valor positivo.
        yield f"holgada_{n}", pesos, valores, capacidad, sum(valores[i] for i in factibles)
    pesos = [1 + i % 7 for i in range(32)]
    capacidad = sum(pesos[::2])
    # La selección de posiciones pares alcanza la cota beneficio <= 3*capacidad.
    yield "ajustada_32", pesos, [3 * p for p in pesos], capacidad, 3 * capacidad


def comprobar(res, pesos, valores, capacidad, referencia):
    indices = res["objetos_seleccionados"]
    if (any(type(i) is not int or not 0 <= i < len(pesos) for i in indices)
            or indices != sorted(set(indices))):
        raise RuntimeError("Reconstrucción con índices inválidos o repetidos.")
    peso = sum(pesos[i] for i in indices)
    beneficio = sum(valores[i] for i in indices)
    if not (peso == res["peso_total"] <= capacidad and beneficio == res["beneficio_maximo"] == referencia):
        raise RuntimeError("La selección incumple la capacidad o el óptimo certificado.")


def medir_caso(nombre, pesos, valores, capacidad, referencia):
    tiempos = {f: [] for f in VERSIONES}
    picos = {f: [] for f in VERSIONES}
    soluciones = {}
    lote = max(1, min(512, 24000 // ((len(pesos) + 1) * (capacidad + 1))))
    for funcion in VERSIONES:
        soluciones[funcion] = funcion(pesos, valores, capacidad)
        comprobar(soluciones[funcion], pesos, valores, capacidad, referencia)
    for ronda in range(9):
        orden = VERSIONES if ronda % 2 == 0 else VERSIONES[::-1]
        for funcion in orden:
            inicio = perf_counter_ns()
            for _ in range(lote):
                funcion(pesos, valores, capacidad)
            tiempos[funcion].append((perf_counter_ns() - inicio) / (1_000_000 * lote))
    for _ in range(3):
        for funcion in VERSIONES:
            gc.collect()
            tracemalloc.start()
            try:
                resultado = funcion(pesos, valores, capacidad)
                pico = tracemalloc.get_traced_memory()[1]
            finally:
                tracemalloc.stop()
            comprobar(resultado, pesos, valores, capacidad, referencia)
            picos[funcion].append(pico / 1024)
    for funcion in VERSIONES:
        t, m = statistics.median(tiempos[funcion]), statistics.median(picos[funcion])
        t_base = statistics.median(tiempos[VERSIONES[0]])
        m_base = statistics.median(picos[VERSIONES[0]])
        yield dict(caso=nombre, instancia_id=huella(pesos, valores, capacidad),
                   n=len(pesos), capacidad=capacidad, estrategia=funcion.__name__,
                   estado="completada", tiempo_ms=t, memoria_kib=m,
                   beneficio=soluciones[funcion]["beneficio_maximo"], optimo_referencia=referencia,
                   peso_total=soluciones[funcion]["peso_total"], lote=lote,
                   mejora_tiempo_pct=100 * (1 - t / t_base),
                   mejora_memoria_pct=100 * (1 - m / m_base),
                   muestras_ms=json.dumps(tiempos[funcion]), muestras_kib=json.dumps(picos[funcion]))


def medir(salida=RUTA_OPTIMIZACION):
    serie = uuid.uuid4().hex
    hardware = detectar_hardware_real()
    entorno = (
        f"CPython {hardware['python_version']} / {hardware['sistema_operativo']} / "
        f"{hardware['cpu_modelo']} / {hardware['ram_total_gb']} GB RAM"
    )
    entorno_csv = {
        "cpu_modelo": hardware["cpu_modelo"],
        "cores_fisicos": hardware["cores_fisicos"],
        "cores_logicos": hardware["cores_logicos"],
        "ram_total_gb": hardware["ram_total_gb"],
        "sistema_operativo": hardware["sistema_operativo"],
        "python_version": hardware["python_version"],
    }
    filas = []
    for caso in casos():
        for fila in medir_caso(*caso):
            filas.append({"serie": serie, "entorno": entorno, **entorno_csv, **fila})
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    # Reemplazar solo una vez terminada y verificada toda la serie.
    with tempfile.NamedTemporaryFile("w", dir=salida.parent, encoding="utf-8",
                                     newline="", delete=False) as tmp:
        escritor = csv.DictWriter(tmp, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)
    Path(tmp.name).replace(salida)
    return salida


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--salida", type=Path, default=RUTA_OPTIMIZACION)
    print(medir(cli.parse_args().salida))
