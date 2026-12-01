"""Heurística voraz por razón valor/peso para la Mochila 0/1."""

from fractions import Fraction

from .programacion_dinamica import validar_entrada


def voraz(pesos: list[int], valores: list[int], capacidad: int) -> dict:
    """
    Resuelve la Mochila 0/1 con una heurística voraz, no óptima en general.

    Ordena los objetos por razón valor/peso descendente y agrega cada objeto si
    cabe. El ordenamiento cuesta O(n log n); la heurística no garantiza el óptimo.
    Como DP, exige pesos enteros positivos (w_i >= 1).
    """
    validar_entrada(pesos, valores, capacidad)
    orden = sorted(
        range(len(pesos)),
        key=lambda i: (-Fraction(valores[i], pesos[i]), i),
    )
    seleccion: list[int] = []
    peso_total = 0
    beneficio_total = 0
    for indice in orden:
        if peso_total + pesos[indice] <= capacidad:
            seleccion.append(indice)
            peso_total += pesos[indice]
            beneficio_total += valores[indice]

    return {
        "beneficio_maximo": beneficio_total,
        "peso_total": peso_total,
        "objetos_seleccionados": sorted(seleccion),
    }
