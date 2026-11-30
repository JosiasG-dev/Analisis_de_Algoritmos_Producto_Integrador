"""
Variante optimizada de Programación Dinámica para la Mochila 0/1.

Integrante 3 — Reducción de filas (objetos inviables) y columnas (capacidad efectiva).
"""
from .programacion_dinamica import resolver_tabla, validar_entrada


def programacion_dinamica_optimizada(
    pesos: list[int],
    valores: list[int],
    capacidad: int,
) -> dict:
    """
    Reduce el tamaño de la tabla DP manteniendo intacta la optimalidad:
    1. Descarta objetos cuyo peso individual supera la capacidad máxima.
    2. Acota la capacidad efectiva al mínimo entre la capacidad dada y la suma
       de pesos de los objetos factibles restantes.
    3. Preserva los índices base 0 originales en el resultado devuelto.
    """
    validar_entrada(pesos, valores, capacidad)
    factibles = [i for i, peso in enumerate(pesos) if peso <= capacidad]
    # Ningún subconjunto factible puede pesar más que todos sus objetos juntos.
    capacidad_efectiva = min(capacidad, sum(pesos[i] for i in factibles))
    return resolver_tabla(pesos, valores, capacidad_efectiva, factibles)
