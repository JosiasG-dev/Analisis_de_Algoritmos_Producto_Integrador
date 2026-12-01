"""
Pruebas exhaustivas para Programación Dinámica Optimizada (arreglo 1D + bytearray).

Verifica concordancia exacta contra `programacion_dinamica` y `fuerza_bruta`
en más de 200 instancias aleatorias con semilla fija, además de casos borde,
empates y validación estricta de contrato.
"""

import random
import pytest

from algoritmos.fuerza_bruta import fuerza_bruta
from algoritmos.programacion_dinamica import programacion_dinamica
from algoritmos.programacion_dinamica_optimizada import programacion_dinamica_optimizada


def _validar_solucion_factible(res: dict, pesos: list[int], valores: list[int], capacidad: int) -> None:
    indices = res["objetos_seleccionados"]
    assert isinstance(res, dict)
    assert set(res.keys()) == {"beneficio_maximo", "peso_total", "objetos_seleccionados"}
    assert indices == sorted(set(indices))
    assert all(isinstance(i, int) and 0 <= i < len(pesos) for i in indices)
    assert res["peso_total"] == sum(pesos[i] for i in indices) <= capacidad
    assert res["beneficio_maximo"] == sum(valores[i] for i in indices)


class TestCasosBordeYEmpates:
    """Casos límite, objetos inviables, capacidad cero y empates de beneficio."""

    def test_listas_vacias_y_capacidad_cero(self):
        assert programacion_dinamica_optimizada([], [], 10) == {
            "beneficio_maximo": 0,
            "peso_total": 0,
            "objetos_seleccionados": [],
        }
        assert programacion_dinamica_optimizada([2, 3, 4], [10, 20, 30], 0) == {
            "beneficio_maximo": 0,
            "peso_total": 0,
            "objetos_seleccionados": [],
        }

    def test_ningun_objeto_cabe_y_beneficios_cero(self):
        assert programacion_dinamica_optimizada([10, 12, 15], [50, 60, 70], 9) == {
            "beneficio_maximo": 0,
            "peso_total": 0,
            "objetos_seleccionados": [],
        }
        assert programacion_dinamica_optimizada([2, 3], [0, 0], 5) == {
            "beneficio_maximo": 0,
            "peso_total": 0,
            "objetos_seleccionados": [],
        }

    def test_empates_equivalentes_a_dp_base(self):
        casos = [
            ([3, 3], [9, 9], 3),
            ([2, 3, 5], [10, 15, 25], 5),
            ([4, 4, 2, 2], [20, 20, 10, 10], 4),
            ([1, 2, 3, 4], [10, 20, 30, 40], 5),
        ]
        for pesos, valores, capacidad in casos:
            res_opt = programacion_dinamica_optimizada(pesos, valores, capacidad)
            res_dp = programacion_dinamica(pesos, valores, capacidad)
            res_fb = fuerza_bruta(pesos, valores, capacidad)
            _validar_solucion_factible(res_opt, pesos, valores, capacidad)
            assert res_opt["beneficio_maximo"] == res_dp["beneficio_maximo"] == res_fb["beneficio_maximo"]

    def test_validacion_dominio_pesos_positivos(self):
        with pytest.raises(ValueError):
            programacion_dinamica_optimizada([0, 2], [10, 20], 5)
        with pytest.raises(ValueError):
            programacion_dinamica_optimizada([-1, 2], [10, 20], 5)
        with pytest.raises(TypeError):
            programacion_dinamica_optimizada([True, 2], [10, 20], 5)  # type: ignore[list-item]


class TestConcordanciaAleatoria220Instancias:
    """Compara DP optimizada 1D contra DP 2D y Fuerza Bruta en 220 instancias reproducibles."""

    def test_concordancia_220_instancias_contra_dp_y_fuerza_bruta(self):
        rng = random.Random(20261130)
        for idx in range(220):
            if idx < 10:
                n = 0 if idx < 3 else rng.randint(1, 5)
                capacidad = 0 if idx in (3, 4) else rng.randint(0, 15)
            else:
                n = rng.randint(1, 12)
                capacidad = rng.randint(0, 80)

            pesos = [rng.randint(1, 25) for _ in range(n)]
            valores = [rng.randint(0, 60) for _ in range(n)]

            pesos_copia = pesos.copy()
            valores_copia = valores.copy()

            res_opt = programacion_dinamica_optimizada(pesos, valores, capacidad)
            res_dp = programacion_dinamica(pesos, valores, capacidad)
            res_fb = fuerza_bruta(pesos, valores, capacidad)

            assert pesos == pesos_copia
            assert valores == valores_copia
            _validar_solucion_factible(res_opt, pesos, valores, capacidad)
            assert res_opt["beneficio_maximo"] == res_dp["beneficio_maximo"]
            assert res_opt["beneficio_maximo"] == res_fb["beneficio_maximo"]

    def test_concordancia_instancias_medianas_holgadas_contra_dp_base(self):
        rng = random.Random(778899)
        for _ in range(30):
            n = rng.randint(15, 45)
            pesos = [rng.randint(1, 60) for _ in range(n)]
            valores = [rng.randint(1, 100) for _ in range(n)]
            capacidad = rng.randint(20, sum(pesos) + 50)

            res_opt = programacion_dinamica_optimizada(pesos, valores, capacidad)
            res_dp = programacion_dinamica(pesos, valores, capacidad)
            _validar_solucion_factible(res_opt, pesos, valores, capacidad)
            assert res_opt["beneficio_maximo"] == res_dp["beneficio_maximo"]
