"""
Módulo de Medición Real de Sostenibilidad con CodeCarbon (Multi-Estrategia).

Integrante 1 — Modelado y Sostenibilidad.
Detecta el hardware real de la máquina, mide el consumo energético (kWh) y
emisiones de CO2 equivalente por cada par (estrategia, n) cubriendo las 5
implementaciones del proyecto, y guarda los resultados en resultados/emisiones.csv.
"""

from __future__ import annotations
import csv
import multiprocessing
from pathlib import Path
import platform
from queue import Empty
import time
from typing import Any

from codecarbon import OfflineEmissionsTracker
import cpuinfo
import psutil

from algoritmos.backtracking import backtracking
from algoritmos.fuerza_bruta import fuerza_bruta
from algoritmos.programacion_dinamica import programacion_dinamica
from algoritmos.programacion_dinamica_optimizada import programacion_dinamica_optimizada
from algoritmos.voraz import voraz
from experimentacion.configuracion import TIMEOUT_S
from experimentacion.generador_datos import TAMANOS_ESTANDAR, generar_instancia

RAIZ_PROYECTO = Path(__file__).resolve().parents[1]
RUTA_EMISIONES = RAIZ_PROYECTO / "resultados" / "emisiones.csv"

ESTRATEGIAS = {
    "fuerza_bruta": fuerza_bruta,
    "backtracking": backtracking,
    "programacion_dinamica": programacion_dinamica,
    "programacion_dinamica_optimizada": programacion_dinamica_optimizada,
    "voraz": voraz,
}


def detectar_hardware_real() -> dict[str, Any]:
    """Detecta las especificaciones reales del hardware del sistema anfitrión."""
    try:
        info_cpu = cpuinfo.get_cpu_info()
        modelo_cpu = info_cpu.get("brand_raw") or platform.processor() or "Desconocido"
    except Exception:
        modelo_cpu = platform.processor() or "Desconocido"

    cores_fisicos = psutil.cpu_count(logical=False) or 0
    cores_logicos = psutil.cpu_count(logical=True) or 0
    ram_total_gb = round(psutil.virtual_memory().total / (1024 ** 3), 2)
    ram_disponible_gb = round(psutil.virtual_memory().available / (1024 ** 3), 2)
    so_nombre = f"{platform.system()} {platform.release()} (Build {platform.version()})"
    arquitectura = platform.machine()
    python_ver = platform.python_version()

    return {
        "cpu_modelo": modelo_cpu,
        "cores_fisicos": cores_fisicos,
        "cores_logicos": cores_logicos,
        "ram_total_gb": ram_total_gb,
        "ram_disponible_gb": ram_disponible_gb,
        "sistema_operativo": so_nombre,
        "arquitectura": arquitectura,
        "python_version": python_ver,
    }


def _formatear_hardware(hw: dict[str, Any]) -> str:
    return (
        f"{hw['cpu_modelo']} | {hw['cores_fisicos']}C/{hw['cores_logicos']}T | "
        f"{hw['ram_total_gb']} GB RAM | {hw['sistema_operativo']} | Python {hw['python_version']}"
    )


def _probar_timeout_worker(
    nombre: str,
    pesos: list[int],
    valores: list[int],
    capacidad: int,
    cola: multiprocessing.Queue,
) -> None:
    fn = ESTRATEGIAS[nombre]
    t0 = time.perf_counter()
    fn(pesos, valores, capacidad)
    cola.put(time.perf_counter() - t0)


def _verificar_tiempo_base(
    nombre: str,
    pesos: list[int],
    valores: list[int],
    capacidad: int,
) -> float | None:
    """Ejecuta cada estrategia en un subproceso con el timeout compartido."""
    ctx = multiprocessing.get_context("spawn")
    cola: multiprocessing.Queue = ctx.Queue()
    proc = ctx.Process(target=_probar_timeout_worker, args=(nombre, pesos, valores, capacidad, cola))
    proc.start()
    proc.join(timeout=TIMEOUT_S)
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


def _calcular_repeticiones_lote(tiempo_unitario_s: float, duracion_objetivo_s: float = 1.2) -> int:
    """Calcula repeticiones en lote para garantizar mediciones no nulas en CodeCarbon."""
    if tiempo_unitario_s >= duracion_objetivo_s:
        return 1
    return max(1, min(100_000, int(duracion_objetivo_s / max(tiempo_unitario_s, 1e-6))))


def medir_sostenibilidad_par(
    nombre_estrategia: str,
    n: int,
    pesos: list[int],
    valores: list[int],
    capacidad: int,
    hardware: dict[str, Any],
    pais_iso: str = "MEX",
) -> dict[str, Any]:
    """Mide energía y emisiones reales con CodeCarbon para un par (estrategia, n)."""
    hw_str = _formatear_hardware(hardware)
    base_fila = {
        "estrategia": nombre_estrategia,
        "n": n,
        "capacidad": capacidad,
        "cpu": hardware["cpu_modelo"],
        "cpu_modelo": hardware["cpu_modelo"],
        "cores_fisicos": hardware["cores_fisicos"],
        "cores_logicos": hardware["cores_logicos"],
        "ram_total_gb": hardware["ram_total_gb"],
        "sistema_operativo": hardware["sistema_operativo"],
        "python_version": hardware["python_version"],
        "hardware_verificado": hw_str,
    }

    t_unitario = _verificar_tiempo_base(nombre_estrategia, pesos, valores, capacidad)
    if t_unitario is None:
        return {
            **base_fila,
            "estado": "timeout",
            "repeticiones": 0,
            "duracion_s": "",
            "duracion_promedio_s": "",
            "energia_kwh": "",
            "energia_promedio_kwh": "",
            "emisiones_kg_co2": "",
            "emisiones_g_co2": "",
            "emisiones_promedio_g": "",
        }

    repeticiones = _calcular_repeticiones_lote(t_unitario)
    fn = ESTRATEGIAS[nombre_estrategia]

    tracker = OfflineEmissionsTracker(
        country_iso_code=pais_iso,
        measure_power_secs=1,
        save_to_file=False,
        log_level="error",
    )

    tracker.start()
    t0 = time.perf_counter()
    for _ in range(repeticiones):
        fn(pesos, valores, capacidad)
    duracion_s = time.perf_counter() - t0
    emisiones_kg = tracker.stop()

    data = tracker.final_emissions_data
    energia_kwh = getattr(data, "energy_consumed", 0.0) or 0.0
    emisiones_kg_val = emisiones_kg if emisiones_kg is not None else 0.0
    emisiones_g_val = emisiones_kg_val * 1000.0

    return {
        **base_fila,
        "estado": "completada",
        "repeticiones": repeticiones,
        "duracion_s": round(duracion_s, 6),
        "duracion_promedio_s": round(duracion_s / repeticiones, 9),
        "energia_kwh": f"{energia_kwh:.8e}",
        "energia_promedio_kwh": f"{energia_kwh / repeticiones:.8e}",
        "emisiones_kg_co2": f"{emisiones_kg_val:.8e}",
        "emisiones_g_co2": round(emisiones_g_val, 8),
        "emisiones_promedio_g": f"{emisiones_g_val / repeticiones:.8e}",
    }


def ejecutar_benchmark_sostenibilidad(
    tamanos: list[int] | None = None,
    ruta_csv: Path | str = RUTA_EMISIONES,
    seed: int = 42,
) -> list[dict[str, Any]]:
    """Ejecuta CodeCarbon desglosado por (estrategia, n) para las 5 implementaciones."""
    if tamanos is None:
        tamanos = TAMANOS_ESTANDAR

    hardware = detectar_hardware_real()
    hw_str = _formatear_hardware(hardware)

    print("=" * 98)
    print(" MEDICIÓN DE SOSTENIBILIDAD CON CODECARBON — 5 ESTRATEGIAS (MOCHILA 0/1)")
    print("=" * 98)
    print(f" Hardware verificado: {hw_str}")
    print("=" * 98)
    print(
        f"{'Estrategia':<32} | {'n':<4} | {'Estado':<15} | {'Repet':<7} | "
        f"{'Dur (s)':<8} | {'Energía (kWh)':<14} | {'CO2 (kg)':<14}"
    )
    print("-" * 98)

    resultados: list[dict[str, Any]] = []
    estrategias_en_timeout: set[str] = set()

    for n in tamanos:
        pesos, valores, capacidad = generar_instancia(n, seed=seed)
        for nombre in ESTRATEGIAS:
            if nombre in estrategias_en_timeout:
                fila = {
                    "estrategia": nombre,
                    "n": n,
                    "capacidad": capacidad,
                    "cpu": hardware["cpu_modelo"],
                    "cpu_modelo": hardware["cpu_modelo"],
                    "cores_fisicos": hardware["cores_fisicos"],
                    "cores_logicos": hardware["cores_logicos"],
                    "ram_total_gb": hardware["ram_total_gb"],
                    "sistema_operativo": hardware["sistema_operativo"],
                    "python_version": hardware["python_version"],
                    "hardware_verificado": hw_str,
                    "estado": "omitida_timeout",
                    "repeticiones": 0,
                    "duracion_s": "",
                    "duracion_promedio_s": "",
                    "energia_kwh": "",
                    "energia_promedio_kwh": "",
                    "emisiones_kg_co2": "",
                    "emisiones_g_co2": "",
                    "emisiones_promedio_g": "",
                }
                resultados.append(fila)
                print(
                    f"{nombre:<32} | {n:<4} | {'omitida_timeout':<15} | {0:<7} | "
                    f"{'N/A':<8} | {'N/A':<14} | {'N/A':<14}"
                )
                continue

            fila = medir_sostenibilidad_par(
                nombre, n, pesos, valores, capacidad, hardware
            )
            if fila["estado"] == "timeout":
                estrategias_en_timeout.add(nombre)
                print(
                    f"{nombre:<32} | {n:<4} | {'timeout':<15} | {0:<7} | "
                    f"{f'>{TIMEOUT_S:.1f}':<8} | {'N/A':<14} | {'N/A':<14}"
                )
            else:
                print(
                    f"{nombre:<32} | {n:<4} | {'completada':<15} | {fila['repeticiones']:<7} | "
                    f"{fila['duracion_s']:<8.4f} | {fila['energia_kwh']:<14} | {fila['emisiones_kg_co2']:<14}"
                )
            resultados.append(fila)

    destino = Path(ruta_csv)
    destino.parent.mkdir(parents=True, exist_ok=True)
    campos = [
        "estrategia", "n", "capacidad", "estado", "repeticiones",
        "duracion_s", "duracion_promedio_s", "energia_kwh", "energia_promedio_kwh",
        "emisiones_kg_co2", "emisiones_g_co2", "emisiones_promedio_g",
        "cpu", "cpu_modelo", "cores_fisicos", "cores_logicos", "ram_total_gb",
        "sistema_operativo", "python_version", "hardware_verificado",
    ]
    with destino.open(mode="w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(resultados)

    print("-" * 98)
    print(f"[OK] Resultados guardados en: {destino}\n")
    return resultados


if __name__ == "__main__":
    ejecutar_benchmark_sostenibilidad()
