"""
Variante optimizada en memoria de Programación Dinámica para la Mochila 0/1.

Integrante 3 — Arreglo 1D de tamaño (capacidad_efectiva + 1) recorrido de mayor a
menor, filtrado de objetos inviables (w_i > W), acotamiento de capacidad efectiva
y matriz de decisiones compacta en `bytearray` para reconstrucción exacta.
"""
from .programacion_dinamica import validar_entrada


def programacion_dinamica_optimizada(
    pesos: list[int],
    valores: list[int],
    capacidad: int,
) -> dict:
    """
    Resuelve la Mochila 0/1 conservando optimalidad exacta con menor consumo de RAM.

    Optimizaciones aplicadas:
    1. Descarta objetos cuyo peso individual supera `capacidad` (m <= n factibles).
    2. Acota la capacidad efectiva a C = min(capacidad, sum(pesos[i] para i en factibles)).
    3. Reemplaza la matriz 2D de enteros Python (n+1)x(W+1) por un único arreglo
       unidimensional `dp` de longitud (C + 1) recorrido de mayor a menor.
    4. Para reconstruir `objetos_seleccionados` exactamente (contrato obligatorio),
       registra por cada objeto factible un `bytearray(C + 1)` (1 byte por celda en
       lugar de referencias a objetos `int` de Python).

    Complejidad:
    - Temporal: Theta(n + m * C), peor caso O(n * W).
    - Espacial de entrada: Theta(n).
    - Espacial auxiliar: Theta(C) para el vector DP + Theta(m * C) bytes en `bytearray`
      para la reconstrucción de índices (en Python reduce ~8-30x el consumo frente a
      `list[list[int]]`, manteniendo la cota asintótica O(m * C) cuando se requiere
      reconstruir la selección; sin reconstrucción bastaría Theta(C)).

    Dominio del contrato:
    - Exige pesos enteros positivos (w_i >= 1), valores >= 0 y capacidad >= 0
      (al igual que `programacion_dinamica` y `agente_reglas`; a diferencia de
      `fuerza_bruta` y `backtracking`, que también admiten el borde w_i == 0).
    """
    validar_entrada(pesos, valores, capacidad)
    factibles = [i for i, peso in enumerate(pesos) if peso <= capacidad]
    if not factibles or capacidad == 0:
        return {"beneficio_maximo": 0, "peso_total": 0, "objetos_seleccionados": []}

    capacidad_efectiva = min(capacidad, sum(pesos[i] for i in factibles))
    dp = [0] * (capacidad_efectiva + 1)
    # 1 byte por decisión (i, c): permite reconstruir los índices originales sin guardar enteros.
    decisiones: list[bytearray] = []

    for indice in factibles:
        peso = pesos[indice]
        valor = valores[indice]
        fila = bytearray(capacidad_efectiva + 1)
        # Recorrido descendente: garantiza usar valores de la iteración anterior (0/1).
        for disponible in range(capacidad_efectiva, peso - 1, -1):
            incluir = dp[disponible - peso] + valor
            # Desigualdad estricta: ante empate conserva exclusión igual que DP 2D.
            if incluir > dp[disponible]:
                dp[disponible] = incluir
                fila[disponible] = 1
        decisiones.append(fila)

    restante = capacidad_efectiva
    seleccion: list[int] = []
    for fila_idx in range(len(factibles) - 1, -1, -1):
        if decisiones[fila_idx][restante]:
            indice = factibles[fila_idx]
            seleccion.append(indice)
            restante -= pesos[indice]
    seleccion.reverse()

    return {
        "beneficio_maximo": dp[capacidad_efectiva],
        "peso_total": capacidad_efectiva - restante,
        "objetos_seleccionados": seleccion,
    }
