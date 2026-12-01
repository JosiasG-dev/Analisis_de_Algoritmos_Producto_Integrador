"""
Módulo de resolución del Problema de la Mochila 0/1 mediante Backtracking con poda.

Integrante 2 — Búsqueda con poda por factibilidad y cota superior fraccionaria.
"""

from __future__ import annotations
import math

from .fuerza_bruta import _validar_entradas


def backtracking(pesos: list[int], valores: list[int], capacidad: int) -> dict:
    """
    Resuelve el problema de la Mochila 0/1 mediante Backtracking con poda.

    Combina dos mecanismos de poda manteniendo exactitud óptima:
    1. Poda por factibilidad: descarta ramas cuya suma de pesos excede `capacidad`.
    2. Poda por cota superior (Branch & Bound): ordena los candidatos factibles por
       razón valor/peso descendente y calcula la cota fraccionaria del subproblema
       restante; si no puede igualar o superar el mejor beneficio hallado, poda.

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
            "objetos_seleccionados": [],
        }

    # Pre-filtrado de objetos individualmente factibles y ordenamiento por razón v_i / w_i
    # (objetos con peso 0 y valor > 0 primero para establecer rápidamente una buena cota inicial)
    orden = sorted(
        (i for i in range(n) if pesos[i] <= capacidad),
        key=lambda i: (pesos[i] > 0, -(valores[i] / pesos[i]) if pesos[i] > 0 else -valores[i], pesos[i]),
    )
    m = len(orden)
    if m == 0:
        return {
            "beneficio_maximo": 0,
            "peso_total": 0,
            "objetos_seleccionados": [],
        }

    mejor_beneficio = 0
    mejor_peso = 0
    mejores_objetos: list[int] = []
    seleccion_actual: list[int] = []

    def _cota_superior(pos: int, peso_actual: int, beneficio_actual: int) -> int:
        """Calcula una cota superior entera válida mediante relajación fraccionaria."""
        cota = float(beneficio_actual)
        peso_restante = capacidad - peso_actual
        for k in range(pos, m):
            idx = orden[k]
            w = pesos[idx]
            v = valores[idx]
            if w <= peso_restante:
                peso_restante -= w
                cota += v
            else:
                if w > 0:
                    cota += v * (peso_restante / w)
                break
        # Suma de tolerancia mínima para evitar errores de redondeo IEEE-754 en enteros exactos
        return math.floor(cota + 1e-9)

    def _explorar(pos: int, peso_actual: int, beneficio_actual: int) -> None:
        nonlocal mejor_beneficio, mejor_peso, mejores_objetos

        # Actualizar mejor solución si mejora el beneficio, o si empata (>0) con menor peso
        if beneficio_actual > mejor_beneficio:
            mejor_beneficio = beneficio_actual
            mejor_peso = peso_actual
            mejores_objetos = seleccion_actual.copy()
        elif beneficio_actual == mejor_beneficio and mejor_beneficio > 0 and peso_actual < mejor_peso:
            mejor_peso = peso_actual
            mejores_objetos = seleccion_actual.copy()

        if pos == m:
            return

        # Poda por cota superior: si ni siquiera la relajación fraccionaria iguala el óptimo, podar
        if _cota_superior(pos, peso_actual, beneficio_actual) < mejor_beneficio:
            return

        idx = orden[pos]
        w = pesos[idx]
        v = valores[idx]

        # Rama 1: Incluir el objeto (solo si respeta la capacidad -> poda por factibilidad)
        if peso_actual + w <= capacidad:
            seleccion_actual.append(idx)
            _explorar(pos + 1, peso_actual + w, beneficio_actual + v)
            seleccion_actual.pop()

        # Rama 2: Excluir el objeto
        _explorar(pos + 1, peso_actual, beneficio_actual)

    _explorar(0, 0, 0)

    return {
        "beneficio_maximo": mejor_beneficio,
        "peso_total": mejor_peso,
        "objetos_seleccionados": sorted(mejores_objetos),
    }
