"""
Módulo de resolución del Problema de la Mochila 0/1 mediante Programación Dinámica.

Integrante 3 — Estrategia Bottom-Up con matriz bidimensional y reconstrucción.
"""


def validar_entrada(pesos: list[int], valores: list[int], capacidad: int) -> None:
    """
    Valida tipos y restricciones de dominio conforme al contrato del equipo:
    - capacidad: entero no negativo (excluye bool).
    - pesos: lista de enteros estrictamente positivos (excluye bool).
    - valores: lista de enteros no negativos (excluye bool).
    - listas de igual longitud.
    """
    if type(capacidad) is not int:
        raise TypeError("La capacidad debe ser entera.")
    if capacidad < 0:
        raise ValueError("La capacidad debe ser no negativa.")
    if not isinstance(pesos, list) or not isinstance(valores, list):
        raise TypeError("Se esperan dos listas de enteros.")
    if len(pesos) != len(valores):
        raise ValueError("Cada peso debe tener un valor asociado.")
    for peso, valor in zip(pesos, valores):
        if type(peso) is not int or type(valor) is not int:
            raise TypeError("Cada peso y cada valor deben ser enteros.")
        if peso <= 0 or valor < 0:
            raise ValueError("Los pesos deben ser positivos y los valores no negativos.")


def resolver_tabla(
    pesos: list[int],
    valores: list[int],
    capacidad: int,
    indices: list[int] | range,
) -> dict:
    """
    Construye la tabla de programación dinámica D[i, c] para el subconjunto
    ordenado de índices dado y reconstruye los objetos seleccionados.

    En caso de empate entre excluir e incluir (incluir == actual[c]),
    conserva la exclusión del último objeto procesado.
    """
    if not indices or capacidad == 0:
        return {"beneficio_maximo": 0, "peso_total": 0, "objetos_seleccionados": []}

    # Fila base D[0, c] = 0 para todo 0 <= c <= capacidad
    tabla = [[0] * (capacidad + 1)]
    for indice in indices:
        peso, valor = pesos[indice], valores[indice]
        anterior = tabla[-1]
        actual = anterior.copy()
        for disponible in range(peso, capacidad + 1):
            # Leer de la fila anterior impide elegir dos veces el mismo paquete (0/1).
            incluir = anterior[disponible - peso] + valor
            if incluir > actual[disponible]:
                actual[disponible] = incluir
        tabla.append(actual)

    # Reconstrucción inversa de índices originales seleccionados
    restante = capacidad
    seleccion = []
    for fila in range(len(indices), 0, -1):
        if tabla[fila][restante] > tabla[fila - 1][restante]:
            indice = indices[fila - 1]
            seleccion.append(indice)
            restante -= pesos[indice]
    seleccion.reverse()

    return {
        "beneficio_maximo": tabla[-1][capacidad],
        "peso_total": capacidad - restante,
        "objetos_seleccionados": seleccion,
    }


def programacion_dinamica(pesos: list[int], valores: list[int], capacidad: int) -> dict:
    """
    Resuelve la Mochila 0/1 mediante matriz 2D de Programación Dinámica.
    Exige pesos enteros positivos (w_i >= 1), a diferencia de `fuerza_bruta` y
    `backtracking` que admiten el borde w_i == 0.
    Devuelve beneficio óptimo, peso total e índices base 0 ordenados ascendentemente.
    """
    validar_entrada(pesos, valores, capacidad)
    return resolver_tabla(pesos, valores, capacidad, range(len(pesos)))
