"""Pruebas de factibilidad y calidad de la heurística voraz."""

import pytest

from algoritmos.voraz import voraz


def test_voraz_devuelve_solucion_factible_con_indices_ordenados():
    pesos = [10, 20, 30]
    valores = [60, 100, 120]
    resultado = voraz(pesos, valores, 50)

    assert resultado == {
        "beneficio_maximo": 160,
        "peso_total": 30,
        "objetos_seleccionados": [0, 1],
    }
    assert sum(pesos[i] for i in resultado["objetos_seleccionados"]) <= 50


def test_voraz_se_documenta_y_mide_como_no_optima():
    pesos = [10, 20, 30]
    valores = [60, 100, 120]
    resultado = voraz(pesos, valores, 50)

    assert resultado["beneficio_maximo"] < 220


def test_voraz_rechaza_peso_cero_como_dp():
    with pytest.raises(ValueError):
        voraz([0, 2], [5, 6], 2)
