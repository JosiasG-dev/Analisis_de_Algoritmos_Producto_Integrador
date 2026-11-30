"""
Pruebas unitarias para el algoritmo de Fuerza Bruta (Mochila 0/1).

Integrante 1 — Modelado y Algoritmo Base.
Verifica el cumplimiento estricto del contrato de datos, casos normales,
casos de borde y manejo de entradas inválidas.
"""

import pytest
from algoritmos.fuerza_bruta import fuerza_bruta


class TestContratoDatos:
    """Verifica que la función cumpla con la especificación de tipos y formato acordada."""

    def test_estructura_retorno_y_tipos(self):
        pesos = [2, 3, 4, 5]
        valores = [30, 40, 50, 60]
        capacidad = 5
        res = fuerza_bruta(pesos, valores, capacidad)

        assert isinstance(res, dict), "La salida debe ser un diccionario"
        assert "beneficio_maximo" in res, "Debe contener la clave 'beneficio_maximo'"
        assert "peso_total" in res, "Debe contener la clave 'peso_total'"
        assert "objetos_seleccionados" in res, "Debe contener la clave 'objetos_seleccionados'"

        assert isinstance(res["beneficio_maximo"], int), "'beneficio_maximo' debe ser int"
        assert isinstance(res["peso_total"], int), "'peso_total' debe ser int"
        assert isinstance(res["objetos_seleccionados"], list), "'objetos_seleccionados' debe ser list"
        for idx in res["objetos_seleccionados"]:
            assert isinstance(idx, int), "Los índices seleccionados deben ser enteros"

    def test_orden_ascendente_indices(self):
        pesos = [5, 2, 1, 3]
        valores = [10, 20, 30, 40]
        capacidad = 6
        res = fuerza_bruta(pesos, valores, capacidad)

        indices = res["objetos_seleccionados"]
        assert indices == sorted(indices), "Los índices seleccionados deben estar ordenados ascendentemente"

    def test_consistencia_peso_y_beneficio(self):
        pesos = [2, 3, 4, 5]
        valores = [30, 40, 50, 60]
        capacidad = 7
        res = fuerza_bruta(pesos, valores, capacidad)

        indices = res["objetos_seleccionados"]
        peso_recalculado = sum(pesos[i] for i in indices)
        beneficio_recalculado = sum(valores[i] for i in indices)

        assert res["peso_total"] == peso_recalculado
        assert res["beneficio_maximo"] == beneficio_recalculado
        assert res["peso_total"] <= capacidad


class TestCasosNormales:
    """Verifica casos de prueba típicos con soluciones óptimas conocidas."""

    def test_ejemplo_guia_oficial(self):
        """Caso documentado en la Guía de Equipo (Pág. 9): A(2, 30), B(3, 40), C(4, 50), D(5, 60), W=5 -> A+B (70)."""
        pesos = [2, 3, 4, 5]
        valores = [30, 40, 50, 60]
        capacidad = 5
        res = fuerza_bruta(pesos, valores, capacidad)

        assert res["beneficio_maximo"] == 70
        assert res["peso_total"] == 5
        assert res["objetos_seleccionados"] == [0, 1]

    def test_ejemplo_guia_tres_objetos(self):
        """Ejemplo de la guía (Pág. 6): A(2, 30), B(3, 40), C(4, 50), W=5 -> A+B (70)."""
        pesos = [2, 3, 4]
        valores = [30, 40, 50]
        capacidad = 5
        res = fuerza_bruta(pesos, valores, capacidad)

        assert res["beneficio_maximo"] == 70
        assert res["peso_total"] == 5
        assert res["objetos_seleccionados"] == [0, 1]

    def test_todos_los_objetos_caben(self):
        pesos = [1, 2, 3]
        valores = [10, 20, 30]
        capacidad = 10
        res = fuerza_bruta(pesos, valores, capacidad)

        assert res["beneficio_maximo"] == 60
        assert res["peso_total"] == 6
        assert res["objetos_seleccionados"] == [0, 1, 2]

    def test_seleccion_intercalada(self):
        # Objetos: 0:(1, 10), 1:(10, 5), 2:(2, 20), 3:(8, 15)
        # Con capacidad 3: objetos 0 y 2 -> peso 3, beneficio 30
        pesos = [1, 10, 2, 8]
        valores = [10, 5, 20, 15]
        capacidad = 3
        res = fuerza_bruta(pesos, valores, capacidad)

        assert res["beneficio_maximo"] == 30
        assert res["peso_total"] == 3
        assert res["objetos_seleccionados"] == [0, 2]


class TestCasosBorde:
    """Verifica situaciones límite (listas vacías, capacidad cero, objetos que no caben)."""

    def test_listas_vacias(self):
        res = fuerza_bruta([], [], 10)
        assert res == {
            "beneficio_maximo": 0,
            "peso_total": 0,
            "objetos_seleccionados": []
        }

    def test_capacidad_cero(self):
        res = fuerza_bruta([1, 2, 3], [10, 20, 30], 0)
        assert res == {
            "beneficio_maximo": 0,
            "peso_total": 0,
            "objetos_seleccionados": []
        }

    def test_ningun_objeto_cabe(self):
        res = fuerza_bruta([5, 6, 7], [10, 20, 30], 4)
        assert res == {
            "beneficio_maximo": 0,
            "peso_total": 0,
            "objetos_seleccionados": []
        }

    def test_un_solo_objeto_cabe(self):
        res = fuerza_bruta([4], [100], 5)
        assert res["beneficio_maximo"] == 100
        assert res["peso_total"] == 4
        assert res["objetos_seleccionados"] == [0]

    def test_un_solo_objeto_no_cabe(self):
        res = fuerza_bruta([6], [100], 5)
        assert res == {
            "beneficio_maximo": 0,
            "peso_total": 0,
            "objetos_seleccionados": []
        }

    def test_capacidad_exacta_suma_total(self):
        pesos = [2, 3, 5]
        valores = [20, 30, 50]
        capacidad = 10
        res = fuerza_bruta(pesos, valores, capacidad)

        assert res["beneficio_maximo"] == 100
        assert res["peso_total"] == 10
        assert res["objetos_seleccionados"] == [0, 1, 2]

    def test_desempate_menor_peso(self):
        # Dos combinaciones mutuamente excluyentes con valor 50:
        # Objeto 0: peso 5, valor 50
        # Objeto 1: peso 3, valor 50
        # Capacidad 5: no caben ambos juntos (5 + 3 = 8 > 5)
        pesos = [5, 3]
        valores = [50, 50]
        capacidad = 5
        res = fuerza_bruta(pesos, valores, capacidad)

        assert res["beneficio_maximo"] == 50
        assert res["peso_total"] == 3
        assert res["objetos_seleccionados"] == [1]


class TestCasosInvalidos:
    """Verifica que el algoritmo rechace entradas inválidas con las excepciones apropiadas."""

    def test_capacidad_negativa(self):
        with pytest.raises(ValueError, match="no puede ser negativa"):
            fuerza_bruta([2, 3], [10, 20], -1)

    def test_pesos_negativos(self):
        with pytest.raises(ValueError, match="no puede ser negativo"):
            fuerza_bruta([-2, 3], [10, 20], 5)

    def test_valores_negativos(self):
        with pytest.raises(ValueError, match="no puede ser negativo"):
            fuerza_bruta([2, 3], [10, -20], 5)

    def test_longitudes_distintas(self):
        with pytest.raises(ValueError, match="misma longitud"):
            fuerza_bruta([2, 3, 4], [10, 20], 5)

    def test_tipo_capacidad_invalido(self):
        with pytest.raises(TypeError):
            fuerza_bruta([2, 3], [10, 20], "5")  # type: ignore

        with pytest.raises(TypeError):
            fuerza_bruta([2, 3], [10, 20], 5.5)  # type: ignore

        with pytest.raises(TypeError):
            fuerza_bruta([2, 3], [10, 20], True)  # type: ignore

    def test_tipo_pesos_o_valores_invalido(self):
        with pytest.raises(TypeError):
            fuerza_bruta("no_es_lista", [10, 20], 5)  # type: ignore

        with pytest.raises(TypeError):
            fuerza_bruta([2, "3"], [10, 20], 5)  # type: ignore

        with pytest.raises(TypeError):
            fuerza_bruta([2, 3], [10, 20.5], 5)  # type: ignore
