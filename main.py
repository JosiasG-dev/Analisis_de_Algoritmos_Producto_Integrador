"""
Punto de entrada principal (menú interactivo y CLI) del sistema comparativo
para el Problema de la Mochila 0/1.

Integrante 3 — Integración del sistema completo.
"""
import argparse
import importlib
import json
import sys
from pathlib import Path

from agente.agente_reglas import CSV_EMISIONES, CSV_INCLUIDO, recomendar
from algoritmos.fuerza_bruta import fuerza_bruta
from algoritmos.programacion_dinamica import programacion_dinamica
from algoritmos.programacion_dinamica_optimizada import programacion_dinamica_optimizada
from algoritmos.voraz import voraz
from experimentacion.optimizacion import CASO_NORMAL, RUTA_OPTIMIZACION, medir
from sostenibilidad.estimacion_teorica import imprimir_reporte_teorico
from sostenibilidad.sostenibilidad import ejecutar_benchmark_sostenibilidad


def _cargar_backtracking():
    """Carga dinámica opcional de backtracking (Integrante 2) si ya está integrado."""
    try:
        modulo = importlib.import_module("algoritmos.backtracking")
        return getattr(modulo, "backtracking", None)
    except ModuleNotFoundError:
        return None


def resolver(
    accion: str,
    entrada: tuple[list[int], list[int], int],
    prioridad: str,
    max_ms: float | None,
    max_kib: float | None,
    csv_opt: Path,
    permitir_umbrales: bool = False,
):
    """Despacha la acción solicitada sobre las estrategias o el agente de reglas."""
    if accion == "agente":
        return recomendar(
            *entrada,
            csv_opt,
            prioridad=prioridad,
            max_ms=max_ms,
            max_kib=max_kib,
            permitir_umbrales=permitir_umbrales,
            archivo_emisiones=CSV_EMISIONES,
        )["explicacion"]

    versiones = {
        "fuerza_bruta": fuerza_bruta,
        "base": programacion_dinamica,
        "optimizada": programacion_dinamica_optimizada,
        "voraz": voraz,
    }
    bt = _cargar_backtracking()
    if bt is not None:
        versiones["backtracking"] = bt

    if accion == "comparar":
        resultados = {}
        pesos, _, _ = entrada
        for nombre, funcion in versiones.items():
            # Proteger contra explosión combinatoria interactiva en fuerza bruta para n > 22
            if nombre == "fuerza_bruta" and len(pesos) > 22:
                resultados[nombre] = {"omitido": f"n={len(pesos)} excede umbral interactivo (n <= 22)"}
            else:
                resultados[nombre] = funcion(*entrada)
        return resultados

    if accion not in versiones:
        raise ValueError(f"Estrategia '{accion}' aún no disponible en el repositorio.")
    return versiones[accion](*entrada)


def mostrar(resultado) -> None:
    """Imprime texto plano o diccionarios formateados en JSON legible."""
    print(resultado if isinstance(resultado, str) else json.dumps(resultado, ensure_ascii=False, indent=2))


def menu(csv_opt: Path, ruta_optimizacion: Path) -> None:
    """Menú interactivo en consola conforme a la arquitectura del sistema (Guía p. 7)."""
    acciones_entrada = {
        "1": "fuerza_bruta",
        "2": "backtracking",
        "3": "base",
        "4": "optimizada",
        "5": "comparar",
        "6": "agente",
        "7": "voraz",
    }
    while True:
        print(
            "\nSISTEMA DE OPTIMIZACIÓN DE RECURSOS — MOCHILA 0/1\n"
            "1. Fuerza bruta (Integrante 1)\n"
            "2. Backtracking con poda (Integrante 2)\n"
            "3. Programación dinámica original (Integrante 3)\n"
            "4. Programación dinámica optimizada (Integrante 3)\n"
            "5. Comparar algoritmos disponibles\n"
            "6. Agente de recomendación (métricas reales)\n"
            "7. Heurística voraz (no óptima)\n"
            "8. Evaluar sostenibilidad con CodeCarbon (Integrante 1)\n"
            "9. Estimación teórica de consumo (Integrante 1)\n"
            "10. Comparar optimizaciones DP y generar CSV\n"
            "11. Ejecutar pruebas experimentales comparativas (Integrante 2)\n"
            "12. Generar gráficas de escalabilidad (Integrante 2)\n"
            "0. Salir"
        )
        opcion = input("Opción: ").strip()
        if opcion == "0":
            return
        try:
            if opcion == "8":
                ejecutar_benchmark_sostenibilidad()
                continue
            if opcion == "9":
                imprimir_reporte_teorico()
                continue
            if opcion == "10":
                print(f"Mediciones guardadas en {medir(ruta_optimizacion)}")
                continue
            if opcion == "11":
                from experimentacion.experimentos import ejecutar_experimentos
                ejecutar_experimentos()
                continue
            if opcion == "12":
                from experimentacion.graficas import generar_graficas
                generar_graficas()
                continue
            if opcion not in acciones_entrada:
                print("Elige una de las opciones del menú.")
                continue
            if opcion == "2" and _cargar_backtracking() is None:
                print("Módulo algoritmos/backtracking.py (Integrante 2) aún pendiente de integración.")
                continue

            datos = input("Pesos como [2,3,4,5] (Enter usa el caso completo de ejemplo): ").strip()
            entrada = CASO_NORMAL
            if datos:
                entrada = (
                    json.loads(datos),
                    json.loads(input("Valores como [30,40,50,60]: ")),
                    int(input("Capacidad entera: ")),
                )
            prioridad, max_ms, max_kib = "tiempo", None, None
            if opcion == "6":
                prioridad = input("Priorizar tiempo o memoria [tiempo]: ").strip() or "tiempo"
                max_ms = input("Tiempo máximo en ms [sin límite]: ").strip() or None
                max_kib = input("Memoria máxima en KiB [sin límite]: ").strip() or None
            mostrar(
                resolver(
                    acciones_entrada[opcion],
                    entrada,
                    prioridad,
                    max_ms,
                    max_kib,
                    csv_opt,
                    permitir_umbrales=True,
                )
            )
        except (OSError, ValueError, TypeError, OverflowError, MemoryError) as error:
            print(f"Operación rechazada. {error or 'Recursos insuficientes.'}")


def ejecutar_todo() -> None:
    """Regenera los CSV experimentales, las mediciones y todas las gráficas."""
    from experimentacion.experimentos import ejecutar_experimentos
    from experimentacion.graficas import generar_graficas
    from experimentacion.graficas_optimizacion import exportar

    ejecutar_experimentos()
    print(f"Mediciones de optimización guardadas en {medir(RUTA_OPTIMIZACION)}")
    ejecutar_benchmark_sostenibilidad()
    generar_graficas()
    print(f"Gráfica DP guardada en {exportar()}")


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--accion",
        choices=[
            "fuerza_bruta", "backtracking", "base", "optimizada", "voraz", "comparar",
            "agente", "medir", "graficar", "experimentos", "graficas_exp",
            "sostenibilidad", "teoria", "todo",
        ],
    )
    cli.add_argument("--pesos", type=json.loads, default=CASO_NORMAL[0])
    cli.add_argument("--valores", type=json.loads, default=CASO_NORMAL[1])
    cli.add_argument("--capacidad", type=int, default=CASO_NORMAL[2])
    cli.add_argument("--prioridad", choices=["tiempo", "memoria"], default="tiempo")
    cli.add_argument("--max-ms", type=float)
    cli.add_argument("--max-kib", type=float)
    cli.add_argument("--umbrales", action="store_true", help="Permitir reglas por umbrales reales si no hay huella exacta.")
    cli.add_argument("--csv", type=Path, default=CSV_INCLUIDO)
    cli.add_argument("--salida", type=Path)
    args = cli.parse_args()

    if args.accion is None:
        menu(args.csv, args.salida or RUTA_OPTIMIZACION)
    elif args.accion == "medir":
        print(medir(args.salida or RUTA_OPTIMIZACION))
    elif args.accion == "graficar":
        from experimentacion.graficas_optimizacion import FIGURA_INCLUIDA, exportar
        print(exportar(args.csv, args.salida or FIGURA_INCLUIDA))
    elif args.accion == "experimentos":
        from experimentacion.experimentos import RUTA_RESULTADOS, ejecutar_experimentos
        ejecutar_experimentos(ruta_salida=args.salida or RUTA_RESULTADOS)
    elif args.accion == "graficas_exp":
        from experimentacion.graficas import DIR_GRAFICAS_DEFECTO, generar_graficas
        from experimentacion.experimentos import RUTA_RESULTADOS
        csv_fuente = args.csv if args.csv != CSV_INCLUIDO else RUTA_RESULTADOS
        generar_graficas(ruta_csv=csv_fuente, directorio_salida=args.salida or DIR_GRAFICAS_DEFECTO)
    elif args.accion == "sostenibilidad":
        ejecutar_benchmark_sostenibilidad(ruta_csv=str(args.salida or CSV_EMISIONES))
    elif args.accion == "teoria":
        imprimir_reporte_teorico()
    elif args.accion == "todo":
        ejecutar_todo()
    else:
        mostrar(
            resolver(
                args.accion,
                (args.pesos, args.valores, args.capacidad),
                args.prioridad,
                args.max_ms,
                args.max_kib,
                args.csv,
                permitir_umbrales=args.umbrales,
            )
        )


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, OverflowError, MemoryError, ImportError) as error:
        sys.exit(f"Operación rechazada. {error or 'Recursos insuficientes.'}")
    except (EOFError, KeyboardInterrupt):
        sys.exit("\nFin de la sesión.")
