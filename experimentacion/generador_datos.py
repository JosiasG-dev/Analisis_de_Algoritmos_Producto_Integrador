"""
Generador reproducible de instancias para el Problema de la Mochila 0/1.

Integrante 2 — Garantiza entradas idénticas con semillas fijas para comparar
Fuerza Bruta, Backtracking con poda y Programación Dinámica.
"""

from __future__ import annotations
import random

TAMANOS_ESTANDAR: list[int] = [5, 10, 15, 20, 25, 30, 50, 100, 200, 500]


def generar_instancia(
    n: int,
    seed: int = 42,
    peso_min: int = 1,
    peso_max: int = 30,
    valor_min: int = 10,
    valor_max: int = 100,
    factor_capacidad: float = 0.5,
) -> tuple[list[int], list[int], int]:
    """
    Genera una instancia reproducible (pesos, valores, capacidad) para tamaño `n`.
    La semilla efectiva `seed + n` asegura independencia entre tamaños distintos.
    """
    if n < 0:
        raise ValueError("El número de objetos n debe ser no negativo.")
    if n == 0:
        return [], [], 0

    rng = random.Random(seed + n)
    pesos = [rng.randint(peso_min, peso_max) for _ in range(n)]
    valores = [rng.randint(valor_min, valor_max) for _ in range(n)]
    capacidad = max(1, int(sum(pesos) * factor_capacidad))
    return pesos, valores, capacidad


def generar_conjunto_pruebas(
    tamanos: list[int] | None = None,
    seed: int = 42,
) -> list[dict]:
    """Genera la batería completa de instancias reproducibles para los tamaños dados."""
    if tamanos is None:
        tamanos = TAMANOS_ESTANDAR

    instancias = []
    for n in tamanos:
        pesos, valores, capacidad = generar_instancia(n, seed=seed)
        instancias.append({
            "n": n,
            "seed": seed + n,
            "pesos": pesos,
            "valores": valores,
            "capacidad": capacidad,
        })
    return instancias


if __name__ == "__main__":
    for inst in generar_conjunto_pruebas():
        print(
            f"n={inst['n']:3d} | seed={inst['seed']:3d} | W={inst['capacidad']:4d} | "
            f"ejemplo_pesos={inst['pesos'][:5]}"
        )
