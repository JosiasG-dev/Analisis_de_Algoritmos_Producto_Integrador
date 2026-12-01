"""Pruebas del flujo unificado de regeneración."""

import main
from experimentacion import experimentos, graficas, graficas_optimizacion


def test_ejecutar_todo_regenera_todas_las_salidas_en_orden(monkeypatch):
    llamadas = []
    monkeypatch.setattr(
        experimentos, "ejecutar_experimentos",
        lambda: llamadas.append("experimentos"),
    )
    monkeypatch.setattr(
        main, "medir",
        lambda ruta: llamadas.append(("optimizacion", ruta)) or ruta,
    )
    monkeypatch.setattr(
        main, "ejecutar_benchmark_sostenibilidad",
        lambda: llamadas.append("sostenibilidad"),
    )
    monkeypatch.setattr(
        graficas, "generar_graficas",
        lambda: llamadas.append("graficas"),
    )
    monkeypatch.setattr(
        graficas_optimizacion, "exportar",
        lambda: llamadas.append("grafica_dp") or "comparacion_dp.png",
    )

    main.ejecutar_todo()

    assert llamadas == [
        "experimentos",
        ("optimizacion", main.RUTA_OPTIMIZACION),
        "sostenibilidad",
        "graficas",
        "grafica_dp",
    ]
