"""
Pruebas unitarias y de validación cruzada para Backtracking con poda (Mochila 0/1).

Integrante 2 — Verifica el contrato de datos, casos normales, casos de borde,
rechazo de entradas inválidas y concordancia exacta frente a Fuerza Bruta y DP.
"""

import random
import pytest

from algoritmos.backtracking import backtracking
from algoritmos.fuerza_bruta import fuerza_bruta
from algoritmos.programacion_dinamica import programacion_dinamica
from algoritmos.programacion_dinamica_optimizada import programacion_dinamica_optimizada


class TestContratoDatos:
    """Verifica el cumplimiento estricto de tipos, llaves, orden y no mutación."""

    def test_estructura_retorno_y_tipos(self):
        pesos = [2, 3, 4, 5]
        valores = [30, 40, 50, 60]
        res = backtracking(pesos, valores, 5)

        assert isinstance(res, dict)
        assert set(res.keys()) == {"beneficio_maximo", "peso_total", "objetos_seleccionados"}
        assert isinstance(res["beneficio_maximo"], int)
        assert isinstance(res["peso_total"], int)
        assert isinstance(res["objetos_seleccionados"], list)
        assert all(isinstance(idx, int) for idx in res["objetos_seleccionados"])

    def test_orden_ascendente_sin_duplicados_y_sin_mutacion(self):
        pesos = [5, 2, 1, 3]
        valores = [10, 20, 30, 40]
        pesos_orig = pesos.copy()
        valores_orig = valores.copy()
        capacidad = 6

        res = backtracking(pesos, valores, capacidad)
        indices = res["objetos_seleccionados"]

        assert pesos == pesos_orig
        assert valores == valores_orig
        assert indices == sorted(set(indices))
        assert all(0 <= i < len(pesos) for i in indices)
        assert res["peso_total"] == sum(pesos[i] for i in indices) <= capacidad
        assert res["beneficio_maximo"] == sum(valores[i] for i in indices)


class TestCasosNormales:
    """Verifica casos conocidos y escenarios donde la heurística voraz fallaría."""

    def test_ejemplo_guia_oficial(self):
        res = backtracking([2, 3, 4, 5], [30, 40, 50, 60], 5)
        assert res == {"beneficio_maximo": 70, "peso_total": 5, "objetos_seleccionados": [0, 1]}

    def test_ejemplo_guia_tres_objetos(self):
        res = backtracking([2, 3, 4], [30, 40, 50], 5)
        assert res == {"beneficio_maximo": 70, "peso_total": 5, "objetos_seleccionados": [0, 1]}

    def test_todos_los_objetos_caben(self):
        res = backtracking([1, 2, 3], [10, 20, 30], 10)
        assert res == {"beneficio_maximo": 60, "peso_total": 6, "objetos_seleccionados": [0, 1, 2]}

    def test_contraejemplo_voraz_exactitud_01(self):
        # Objeto 0 tiene mayor razón (60/10 = 6.0), pero 1+2 suman 100+120 = 220 <= 50
        pesos = [10, 20, 30]
        valores = [60, 100, 120]
        res = backtracking(pesos, valores, 50)
        assert res == {"beneficio_maximo": 220, "peso_total": 50, "objetos_seleccionados": [1, 2]}


class TestCasosBorde:
    """Verifica situaciones límite compatibles con fuerza_bruta.py."""

    def test_listas_vacias(self):
        assert backtracking([], [], 10) == {"beneficio_maximo": 0, "peso_total": 0, "objetos_seleccionados": []}

    def test_capacidad_cero(self):
        assert backtracking([1, 2, 3], [10, 20, 30], 0) == {
            "beneficio_maximo": 0,
            "peso_total": 0,
            "objetos_seleccionados": [],
        }

    def test_ningun_objeto_cabe(self):
        assert backtracking([5, 6, 7], [10, 20, 30], 4) == {
            "beneficio_maximo": 0,
            "peso_total": 0,
            "objetos_seleccionados": [],
        }

    def test_un_solo_objeto(self):
        assert backtracking([4], [100], 5) == {"beneficio_maximo": 100, "peso_total": 4, "objetos_seleccionados": [0]}
        assert backtracking([6], [100], 5) == {"beneficio_maximo": 0, "peso_total": 0, "objetos_seleccionados": []}

    def test_objeto_peso_cero(self):
        res = backtracking([0, 3], [10, 20], 3)
        assert res == {"beneficio_maximo": 30, "peso_total": 3, "objetos_seleccionados": [0, 1]}

    def test_valores_todos_cero(self):
        res = backtracking([1, 2], [0, 0], 3)
        assert res == {"beneficio_maximo": 0, "peso_total": 0, "objetos_seleccionados": []}

    def test_desempate_menor_peso(self):
        res = backtracking([5, 3], [50, 50], 5)
        assert res == {"beneficio_maximo": 50, "peso_total": 3, "objetos_seleccionados": [1]}


class TestCasosInvalidos:
    """Verifica el rechazo estricto de entradas inválidas idéntico a fuerza_bruta.py."""

    def test_capacidad_negativa(self):
        with pytest.raises(ValueError, match="no puede ser negativa"):
            backtracking([2, 3], [10, 20], -1)

    def test_pesos_negativos(self):
        with pytest.raises(ValueError, match="no puede ser negativo"):
            backtracking([-2, 3], [10, 20], 5)

    def test_valores_negativos(self):
        with pytest.raises(ValueError, match="no puede ser negativo"):
            backtracking([2, 3], [10, -20], 5)

    def test_longitudes_distintas(self):
        with pytest.raises(ValueError, match="misma longitud"):
            backtracking([2, 3, 4], [10, 20], 5)

    def test_tipos_invalidos(self):
        for cap in ("5", 5.5, True):
            with pytest.raises(TypeError):
                backtracking([2, 3], [10, 20], cap)  # type: ignore
        with pytest.raises(TypeError):
            backtracking("no_es_lista", [10, 20], 5)  # type: ignore
        with pytest.raises(TypeError):
            backtracking([2, "3"], [10, 20], 5)  # type: ignore
        with pytest.raises(TypeError):
            backtracking([2, 3], [10, 20.5], 5)  # type: ignore


class TestValidacionCruzada:
    """Comprueba concordancia exacta entre Fuerza Bruta, Backtracking y Programación Dinámica."""

    def test_concordancia_cuatro_algoritmos_aleatorios(self):
        rng = random.Random(202602)
        for _ in range(50):
            n = rng.randint(0, 12)
            pesos = [rng.randint(1, 20) for _ in range(n)]
            valores = [rng.randint(0, 80) for _ in range(n)]
            capacidad = rng.randint(0, max(1, sum(pesos) // 2 + 5))

            res_fb = fuerza_bruta(pesos, valores, capacidad)
            res_bt = backtracking(pesos, valores, capacidad)
            res_dp = programacion_dinamica(pesos, valores, capacidad)
            res_dp_opt = programacion_dinamica_optimizada(pesos, valores, capacidad)

            assert res_bt["beneficio_maximo"] == res_fb["beneficio_maximo"]
            assert res_bt["beneficio_maximo"] == res_dp["beneficio_maximo"]
            assert res_bt["beneficio_maximo"] == res_dp_opt["beneficio_maximo"]

            indices = res_bt["objetos_seleccionados"]
            assert indices == sorted(set(indices))
            assert res_bt["peso_total"] == sum(pesos[i] for i in indices) <= capacidad
            assert res_bt["beneficio_maximo"] == sum(valores[i] for i in indices)

    def test_concordancia_tamano_medio_contra_dp(self):
        """Verifica que la poda resuelve tamaños n=30 con exactitud idéntica a DP optimizada."""
        rng = random.Random(999)
        for n in (25, 30):
            pesos = [rng.randint(1, 30) for _ in range(n)]
            valores = [rng.randint(10, 120) for _ in range(n)]
            capacidad = sum(pesos) // 2

            res_bt = backtracking(pesos, valores, capacidad)
            res_dp_opt = programacion_dinamica_optimizada(pesos, valores, capacidad)

            assert res_bt["beneficio_maximo"] == res_dp_opt["beneficio_maximo"]
            indices = res_bt["objetos_seleccionados"]
            assert res_bt["peso_total"] == sum(pesos[i] for i in indices) <= capacidad
            assert res_bt["beneficio_maximo"] == sum(valores[i] for i in indices)
