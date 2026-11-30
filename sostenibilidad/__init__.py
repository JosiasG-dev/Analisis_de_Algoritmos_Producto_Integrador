"""Módulo de sostenibilidad y estimación teórica para el análisis de algoritmos."""

from .estimacion_teorica import (
    complejidad_fuerza_bruta_combinaciones,
    complejidad_fuerza_bruta_operaciones,
    complejidad_programacion_dinamica,
    generar_tabla_comparativa_teorica,
)
from .sostenibilidad import (
    detectar_hardware_real,
    ejecutar_benchmark_sostenibilidad,
)

__all__ = [
    "complejidad_fuerza_bruta_combinaciones",
    "complejidad_fuerza_bruta_operaciones",
    "complejidad_programacion_dinamica",
    "generar_tabla_comparativa_teorica",
    "detectar_hardware_real",
    "ejecutar_benchmark_sostenibilidad",
]
