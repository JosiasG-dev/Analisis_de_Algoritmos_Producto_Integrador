"""
Módulo de Estimación Teórica del Consumo Computacional y Sostenibilidad.

Integrante 1 — Modelado y Análisis Teórico.
Proporciona el modelo de complejidad operacional, proxy teórico de energía
y comparación matemática entre Fuerza Bruta, Backtracking y Programación Dinámica.
"""

from __future__ import annotations
import math
from typing import Any

from experimentacion.generador_datos import TAMANOS_ESTANDAR, generar_instancia


def complejidad_fuerza_bruta_combinaciones(n: int) -> int:
    """Calcula el número exacto de subconjuntos a explorar: 2^n."""
    if n < 0:
        raise ValueError("n debe ser un entero no negativo.")
    return 2 ** n


def complejidad_fuerza_bruta_operaciones(n: int) -> int:
    """
    Calcula una estimación de operaciones elementales para fuerza bruta:
    Evaluación de peso y beneficio acumulado para cada combinación: O(n * 2^n).
    """
    if n < 0:
        raise ValueError("n debe ser un entero no negativo.")
    return n * (2 ** n)


def complejidad_backtracking_peor_caso(n: int) -> int:
    """
    Calcula la cota teórica del peor caso para Backtracking con poda:
    En instancias adversas sin poda efectiva, el árbol binario conserva O(2^n).
    """
    if n < 0:
        raise ValueError("n debe ser un entero no negativo.")
    return 2 ** n


def complejidad_voraz_ordenamiento(n: int) -> int:
    """Cota asintótica proporcional a n log2(n) para el ordenamiento voraz."""
    if n < 0:
        raise ValueError("n debe ser un entero no negativo.")
    if n == 0:
        return 0
    return n * max(1, math.ceil(math.log2(n)))


def complejidad_programacion_dinamica(n: int, capacidad: int) -> int:
    """Calcula el orden de operaciones para Programación Dinámica estándar: O(n * W)."""
    if n < 0 or capacidad < 0:
        raise ValueError("n y capacidad deben ser no negativos.")
    return n * capacidad


def estimacion_proxy_green_algorithms(operaciones: int, watts_por_op: float = 1.0e-9) -> float:
    """
    Aproximación conceptual basada en principios de Green Algorithms:
    Energía estimada (proxy) proporcional al total de ciclos / operaciones elementales.
    Retorna energía estimada en vatios-hora (Wh).
    """
    return (operaciones * watts_por_op) / 3600.0


def generar_tabla_comparativa_teorica(
    tamanos_n: list[int] | None = None,
    capacidad_w: int | None = None,
) -> list[dict[str, Any]]:
    """
    Genera la tabla comparativa del orden de crecimiento entre Fuerza Bruta,
    Backtracking (peor caso), Programación Dinámica y la heurística voraz.
    """
    if tamanos_n is None:
        tamanos_n = TAMANOS_ESTANDAR

    tabla = []
    base_ops = complejidad_fuerza_bruta_combinaciones(tamanos_n[0]) if tamanos_n else 1

    for n in tamanos_n:
        capacidad = capacidad_w if capacidad_w is not None else generar_instancia(n)[2]
        combinaciones_fb = complejidad_fuerza_bruta_combinaciones(n)
        ops_fb = complejidad_fuerza_bruta_operaciones(n)
        ops_bt_peor = complejidad_backtracking_peor_caso(n)
        ops_voraz = complejidad_voraz_ordenamiento(n)
        ops_dp = complejidad_programacion_dinamica(n, capacidad)
        crecimiento_fb = combinaciones_fb / base_ops

        tabla.append({
            "n": n,
            "capacidad": capacidad,
            "combinaciones_2n_fb": combinaciones_fb,
            "operaciones_n2n_fb": ops_fb,
            "operaciones_2n_bt_peor": ops_bt_peor,
            "operaciones_nw_dp": ops_dp,
            "operaciones_nlogn_voraz": ops_voraz,
            "factor_crecimiento_fb": crecimiento_fb,
            "proxy_energia_fb_wh": estimacion_proxy_green_algorithms(ops_fb),
            "proxy_energia_bt_peor_wh": estimacion_proxy_green_algorithms(ops_bt_peor),
            "proxy_energia_dp_wh": estimacion_proxy_green_algorithms(ops_dp),
        })

    return tabla


def imprimir_reporte_teorico() -> None:
    """Imprime el reporte estructurado en consola para análisis técnico."""
    tamanos = TAMANOS_ESTANDAR
    tabla = generar_tabla_comparativa_teorica(tamanos)

    print("=" * 98)
    print(" ESTIMACIÓN TEÓRICA DE CONSUMO COMPUTACIONAL — MOCHILA 0/1 (3 ESTRATEGIAS)")
    print("=" * 98)
    print("Capacidad W generada con la misma semilla y tamaños que CodeCarbon")
    print("-" * 98)
    print(
        f"{'n':<4} | {'W':<6} | {'2^n (FB)':<11} | {'n*2^n (FB Ops)':<15} | "
        f"{'2^n (BT Peor)':<13} | {'n*W (DP Ops)':<12} | {'n log n (voraz)':<15} | {'Crec. FB':<10}"
    )
    print("-" * 98)

    for fila in tabla:
        print(
            f"{fila['n']:<4} | "
            f"{fila['capacidad']:<6,d} | "
            f"{fila['combinaciones_2n_fb']:<11,d} | "
            f"{fila['operaciones_n2n_fb']:<15,d} | "
            f"{fila['operaciones_2n_bt_peor']:<13,d} | "
            f"{fila['operaciones_nw_dp']:<12,d} | "
            f"{fila['operaciones_nlogn_voraz']:<15,d} | "
            f"{fila['factor_crecimiento_fb']:<10,.1f}x"
        )
    print("=" * 98)
    print("\n[CONCLUSIONES TEÓRICAS]")
    print("1. Fuerza Bruta presenta una explosión combinatoria estricta O(n * 2^n).")
    print("2. Backtracking conserva O(2^n) en el peor caso, pero la poda reduce drásticamente las operaciones efectivas.")
    print("3. Programación Dinámica escala de forma pseudopolinomial O(n * W), independiente de la distribución de valores.")
    print("4. El impacto energético y de CO2eq crece proporcionalmente al número efectivo de operaciones.\n")


if __name__ == "__main__":
    imprimir_reporte_teorico()
