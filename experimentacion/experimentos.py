"""
Ejecución experimental comparativa de las estrategias exactas y heurística voraz.

Integrante 2 — Mide tiempo (time.perf_counter_ns) y memoria pico (tracemalloc)
por separado, con semillas fijas, control estricto de timeout por subproceso,
verificación de optimalidad y detección del hardware real de la máquina.
"""

from __future__ import annotations
import csv
import gc
import multiprocessing
from pathlib import Path
from queue import Empty
import statistics
from time import perf_counter_ns
import tracemalloc
from typing import Any

from algoritmos.backtracking import backtracking
from algoritmos.fuerza_bruta import fuerza_bruta
from algoritmos.programacion_dinamica import programacion_dinamica
from algoritmos.voraz import voraz
from experimentacion.configuracion import TIMEOUT_S
from experimentacion.generador_datos import TAMANOS_ESTANDAR, generar_conjunto_pruebas
from sostenibilidad.sostenibilidad import detectar_hardware_real

RAIZ_PROYECTO = Path(__file__).resolve().parents[1]
RUTA_RESULTADOS = RAIZ_PROYECTO / "resultados" / "resultados.csv"

ESTRATEGIAS = {
    "fuerza_bruta": fuerza_bruta,
    "backtracking": backtracking,
    "programacion_dinamica": programacion_dinamica,
    "voraz": voraz,
}


def _verificar_resultado(
    res: dict[str, Any],
    pesos: list[int],
    valores: list[int],
    capacidad: int,
    optimo_referencia: int,
) -> float:
    """Valida la factibilidad de los índices devueltos y calcula % de optimalidad."""
    indices = res["objetos_seleccionados"]
    if indices != sorted(set(indices)) or any(not 0 <= i < len(pesos) for i in indices):
        raise RuntimeError(f"Índices inválidos en solución: {indices}")
    peso_calc = sum(pesos[i] for i in indices)
    beneficio_calc = sum(valores[i] for i in indices)
    if peso_calc != res["peso_total"] or peso_calc > capacidad:
        raise RuntimeError("La solución viola la restricción de capacidad.")
    if beneficio_calc != res["beneficio_maximo"]:
        raise RuntimeError("El beneficio reportado no coincide con los índices seleccionados.")
    if optimo_referencia == 0:
        return 100.0 if beneficio_calc == 0 else 0.0
    return round(100.0 * beneficio_calc / optimo_referencia, 4)


def _worker_tiempo(
    nombre: str,
    pesos: list[int],
    valores: list[int],
    capacidad: int,
    repeticiones: int,
    cola: multiprocessing.Queue,
) -> None:
    """Subproceso aislado para medir tiempos con perf_counter_ns sin tracemalloc."""
    fn = ESTRATEGIAS[nombre]
    tiempos_ms: list[float] = []
    resultado = None

    # Calentamiento breve cuando el caso es rápido
    if not (nombre == "fuerza_bruta" and len(pesos) >= 18):
        resultado = fn(pesos, valores, capacidad)

    for _ in range(repeticiones):
        t0 = perf_counter_ns()
        resultado = fn(pesos, valores, capacidad)
        dt_ms = (perf_counter_ns() - t0) / 1_000_000.0
        tiempos_ms.append(dt_ms)

    cola.put(("ok", resultado, tiempos_ms))


def _worker_memoria(
    nombre: str,
    pesos: list[int],
    valores: list[int],
    capacidad: int,
    rondas: int,
    cola: multiprocessing.Queue,
) -> None:
    """Subproceso aislado para medir pico de memoria en KiB con tracemalloc."""
    fn = ESTRATEGIAS[nombre]
    picos_kib: list[float] = []
    for _ in range(rondas):
        gc.collect()
        tracemalloc.start()
        try:
            fn(pesos, valores, capacidad)
            pico_bytes = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
        picos_kib.append(pico_bytes / 1024.0)
    cola.put(("ok", picos_kib))


def _ejecutar_con_timeout(target, args: tuple, timeout_s: float) -> Any | None:
    """Ejecuta un worker con límite duro de tiempo y libera recursos si excede."""
    ctx = multiprocessing.get_context("spawn")
    cola: multiprocessing.Queue = ctx.Queue()
    proc = ctx.Process(target=target, args=(*args, cola))
    proc.start()
    proc.join(timeout=timeout_s)
    if proc.is_alive():
        proc.terminate()
        proc.join()
        cola.close()
        return None
    try:
        resultado = cola.get(timeout=1)
    except Empty:
        cola.close()
        return None
    cola.close()
    return resultado


def ejecutar_experimentos(
    tamanos: list[int] | None = None,
    seed: int = 42,
    ruta_salida: Path | str = RUTA_RESULTADOS,
) -> list[dict[str, Any]]:
    """
    Ejecuta la batería experimental sobre las estrategias y guarda
    los resultados reales en `resultados/resultados.csv`.
    """
    if tamanos is None:
        tamanos = TAMANOS_ESTANDAR

    hardware = detectar_hardware_real()
    instancias = generar_conjunto_pruebas(tamanos=tamanos, seed=seed)

    print("=" * 92)
    print(" EVALUACIÓN EXPERIMENTAL — INTEGRANTE 2 (MOCHILA 0/1)")
    print("=" * 92)
    print(f" CPU              : {hardware['cpu_modelo']}")
    print(f" Núcleos          : {hardware['cores_fisicos']} físicos / {hardware['cores_logicos']} lógicos")
    print(f" RAM Total        : {hardware['ram_total_gb']} GB")
    print(f" Sistema          : {hardware['sistema_operativo']} | Python {hardware['python_version']}")
    print(f" Tamaños (n)      : {tamanos} | Semilla base: {seed} | Timeout: {TIMEOUT_S:.1f} s")
    print("=" * 92)
    print(f"{'n':<5} | {'W':<5} | {'Estrategia':<22} | {'Estado':<15} | {'T. Med (ms)':<12} | {'Mem (KiB)':<10} | {'Opt %':<7}")
    print("-" * 92)

    filas: list[dict[str, Any]] = []
    estrategia_timeout: set[str] = set()

    for inst in instancias:
        n = inst["n"]
        pesos = inst["pesos"]
        valores = inst["valores"]
        capacidad = inst["capacidad"]

        # Referencia exacta de optimalidad mediante Programación Dinámica
        optimo_ref = programacion_dinamica(pesos, valores, capacidad)["beneficio_maximo"]

        for nombre in ESTRATEGIAS:
            fila_base = {
                "tamano_n": n,
                "capacidad": capacidad,
                "estrategia": nombre,
                "seed": inst["seed"],
                "optimo_referencia": optimo_ref,
                "cpu_modelo": hardware["cpu_modelo"],
                "cores_fisicos": hardware["cores_fisicos"],
                "cores_logicos": hardware["cores_logicos"],
                "ram_total_gb": hardware["ram_total_gb"],
                "sistema_operativo": hardware["sistema_operativo"],
                "python_version": hardware["python_version"],
            }

            if nombre in estrategia_timeout:
                fila = {
                    **fila_base,
                    "estado": "omitida_timeout",
                    "repeticiones": 0,
                    "tiempo_mediana_ms": None,
                    "tiempo_promedio_ms": None,
                    "memoria_pico_kib": None,
                    "beneficio_obtenido": None,
                    "optimalidad_pct": None,
                    "peso_total": None,
                }
                filas.append(fila)
                print(f"{n:<5} | {capacidad:<5} | {nombre:<22} | {'omitida_timeout':<15} | {'N/A':<12} | {'N/A':<10} | {'N/A':<7}")
                continue

            repeticiones = 1 if (nombre == "fuerza_bruta" and n >= 20) else 7
            rondas_mem = 1 if (nombre == "fuerza_bruta" and n >= 20) else 3

            # Fase 1: Medición aislada de tiempo
            res_t = _ejecutar_con_timeout(
                _worker_tiempo,
                (nombre, pesos, valores, capacidad, repeticiones),
                timeout_s=TIMEOUT_S,
            )
            if res_t is None:
                estrategia_timeout.add(nombre)
                fila = {
                    **fila_base,
                    "estado": "timeout",
                    "repeticiones": 0,
                    "tiempo_mediana_ms": None,
                    "tiempo_promedio_ms": None,
                    "memoria_pico_kib": None,
                    "beneficio_obtenido": None,
                    "optimalidad_pct": None,
                    "peso_total": None,
                }
                filas.append(fila)
                print(f"{n:<5} | {capacidad:<5} | {nombre:<22} | {'timeout':<15} | {f'>{TIMEOUT_S*1000:.0f}':<12} | {'N/A':<10} | {'N/A':<7}")
                continue

            _, resultado, tiempos_ms = res_t
            opt_pct = _verificar_resultado(resultado, pesos, valores, capacidad, optimo_ref)

            # Fase 2: Medición aislada de memoria con tracemalloc
            res_m = _ejecutar_con_timeout(
                _worker_memoria,
                (nombre, pesos, valores, capacidad, rondas_mem),
                timeout_s=TIMEOUT_S,
            )
            mem_kib = round(statistics.median(res_m[1]), 4) if res_m is not None else None

            t_med = round(statistics.median(tiempos_ms), 6)
            t_prom = round(statistics.mean(tiempos_ms), 6)

            fila = {
                **fila_base,
                "estado": "completada",
                "repeticiones": repeticiones,
                "tiempo_mediana_ms": t_med,
                "tiempo_promedio_ms": t_prom,
                "memoria_pico_kib": mem_kib,
                "beneficio_obtenido": resultado["beneficio_maximo"],
                "optimalidad_pct": opt_pct,
                "peso_total": resultado["peso_total"],
            }
            filas.append(fila)
            mem_txt = f"{mem_kib:.3f}" if mem_kib is not None else "N/A"
            print(f"{n:<5} | {capacidad:<5} | {nombre:<22} | {'completada':<15} | {t_med:<12.4f} | {mem_txt:<10} | {opt_pct:<7.1f}")

    destino = Path(ruta_salida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    campos = [
        "tamano_n", "capacidad", "estrategia", "seed", "optimo_referencia",
        "cpu_modelo", "cores_fisicos", "cores_logicos", "ram_total_gb",
        "sistema_operativo", "python_version", "estado", "repeticiones",
        "tiempo_mediana_ms",
        "tiempo_promedio_ms", "memoria_pico_kib", "beneficio_obtenido",
        "optimalidad_pct", "peso_total",
    ]
    with destino.open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(filas)

    print("-" * 92)
    print(f"[OK] Resultados guardados en: {destino}\n")
    return filas


if __name__ == "__main__":
    ejecutar_experimentos()
