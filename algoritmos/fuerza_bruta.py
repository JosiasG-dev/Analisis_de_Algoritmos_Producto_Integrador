"""
Módulo de resolución del Problema de la Mochila 0/1 mediante Fuerza Bruta.

Integrante 1 — Modelado y Algoritmo Base.
"""

from __future__ import annotations
import itertools
from typing import Any


def _validar_entradas(pesos: Any, valores: Any, capacidad: Any) -> None:
    """Valida los tipos y restricciones de las entradas según el contrato de datos."""
    # Validación de tipos principales
    if isinstance(capacidad, bool) or not isinstance(capacidad, int):
        raise TypeError(f"La capacidad debe ser un número entero, se recibió {type(capacidad).__name__}.")

    if not isinstance(pesos, list) or not isinstance(valores, list):
        raise TypeError("Los pesos y valores deben ser proporcionados como listas de enteros.")

    # Validación de longitud
    if len(pesos) != len(valores):
        raise ValueError(
            f"Las listas de pesos y valores deben tener la misma longitud "
            f"(pesos: {len(pesos)}, valores: {len(valores)})."
        )

    # Validación de capacidad no negativa
    if capacidad < 0:
        raise ValueError(f"La capacidad de la mochila no puede ser negativa (recibido: {capacidad}).")

    # Validación de elementos individuales
    for i, w in enumerate(pesos):
        if isinstance(w, bool) or not isinstance(w, int):
            raise TypeError(f"El peso en el índice {i} debe ser un entero (recibido {type(w).__name__}).")
        if w < 0:
            raise ValueError(f"El peso en el índice {i} no puede ser negativo (recibido: {w}).")

    for i, v in enumerate(valores):
        if isinstance(v, bool) or not isinstance(v, int):
            raise TypeError(f"El valor en el índice {i} debe ser un entero (recibido {type(v).__name__}).")
        if v < 0:
            raise ValueError(f"El valor en el índice {i} no puede ser negativo (recibido: {v}).")


def fuerza_bruta(pesos: list[int], valores: list[int], capacidad: int) -> dict:
    """
    Resuelve el problema de la Mochila 0/1 mediante búsqueda exhaustiva (fuerza bruta).

    Examina sistemáticamente las 2^n combinaciones posibles de objetos para encontrar
    aquella que maximice el beneficio total respetando la restricción de capacidad.

    Parámetros:
        pesos (list[int]): Lista de pesos de cada objeto (enteros >= 0; acepta el caso de borde 0,
                           a diferencia de DP/DP optimizada y el agente que exigen pesos >= 1).
        valores (list[int]): Lista de valores de cada objeto (enteros no negativos).
        capacidad (int): Capacidad máxima de la mochila (entero no negativo).

    Retorna:
        dict: Diccionario conforme al contrato de datos obligatorio:
            {
                "beneficio_maximo": int,
                "peso_total": int,
                "objetos_seleccionados": list[int]  # índices base 0 ordenados ascendentemente
            }

    Lanza:
        TypeError: Si los parámetros o sus elementos no son del tipo entero / lista esperado.
        ValueError: Si la capacidad es negativa, las listas difieren en longitud,
                    o existen pesos o valores negativos.
    """
    _validar_entradas(pesos, valores, capacidad)

    n = len(pesos)
    if n == 0 or capacidad == 0:
        return {
            "beneficio_maximo": 0,
            "peso_total": 0,
            "objetos_seleccionados": []
        }

    mejor_beneficio = 0
    mejor_peso = 0
    mejores_objetos: list[int] = []

    # Exploración exhaustiva de todas las 2^n combinaciones posibles
    for r in range(1, n + 1):
        for combo in itertools.combinations(range(n), r):
            peso_actual = sum(pesos[i] for i in combo)
            if peso_actual <= capacidad:
                beneficio_actual = sum(valores[i] for i in combo)
                if beneficio_actual > mejor_beneficio:
                    mejor_beneficio = beneficio_actual
                    mejor_peso = peso_actual
                    mejores_objetos = list(combo)
                elif beneficio_actual == mejor_beneficio and mejor_beneficio > 0:
                    # Desempate determinista: preferir combinación de menor peso total
                    if peso_actual < mejor_peso:
                        mejor_peso = peso_actual
                        mejores_objetos = list(combo)

    return {
        "beneficio_maximo": mejor_beneficio,
        "peso_total": mejor_peso,
        "objetos_seleccionados": sorted(mejores_objetos)
    }
