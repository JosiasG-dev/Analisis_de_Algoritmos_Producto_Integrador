"""
Generación de gráficas comparativas de escalabilidad (Tiempo y Memoria vs. n).

Integrante 2 — Lee resultados reales desde `resultados/resultados.csv` con `csv`
y genera figuras PNG de alta resolución en `resultados/graficas/`.
"""

from __future__ import annotations
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from experimentacion.configuracion import TIMEOUT_S

RAIZ_PROYECTO = Path(__file__).resolve().parents[1]
RUTA_CSV_DEFECTO = RAIZ_PROYECTO / "resultados" / "resultados.csv"
DIR_GRAFICAS_DEFECTO = RAIZ_PROYECTO / "resultados" / "graficas"

ESTILOS_ESTRATEGIAS = {
    "fuerza_bruta": {"label": "Fuerza Bruta O(n·2ⁿ)", "color": "#dc2626", "marker": "o"},
    "backtracking": {"label": "Backtracking con poda O(2ⁿ)", "color": "#0f766e", "marker": "s"},
    "programacion_dinamica": {"label": "Programación Dinámica O(n·W)", "color": "#1d4ed8", "marker": "^"},
    "voraz": {"label": "Voraz (heurística O(n log n))", "color": "#9333ea", "marker": "D"},
}


def _configurar_eje(ax, titulo: str, ylabel: str, todos_n: list[int]) -> None:
    ax.set_title(titulo, loc="left", fontsize=12, fontweight="bold", color="#0f172a")
    ax.set_xlabel("Número de objetos (n)", fontsize=10, color="#1e293b")
    ax.set_ylabel(ylabel, fontsize=10, color="#1e293b")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks(todos_n)
    ax.set_xticklabels([str(x) for x in todos_n])
    ax.minorticks_off()
    ax.grid(True, which="major", linestyle="--", linewidth=0.7, color="#cbd5e1", alpha=0.8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def _graficar_metrica(
    ax,
    filas: list[dict[str, str]],
    columna: str,
    titulo: str,
    ylabel: str,
    todos_n: list[int],
    marcar_timeout: bool = False,
) -> None:
    _configurar_eje(ax, titulo, ylabel, todos_n)
    completadas = [fila for fila in filas if fila["estado"] == "completada" and fila[columna]]

    for clave, estilo in ESTILOS_ESTRATEGIAS.items():
        sub = sorted(
            (fila for fila in completadas if fila["estrategia"] == clave),
            key=lambda fila: int(fila["tamano_n"]),
        )
        if not sub:
            continue
        ax.plot(
            [int(fila["tamano_n"]) for fila in sub],
            [float(fila[columna]) for fila in sub],
            label=estilo["label"],
            color=estilo["color"],
            marker=estilo["marker"],
            linewidth=2.0,
            markersize=6,
        )

    if marcar_timeout:
        timeouts = [
            fila for fila in filas
            if fila["estrategia"] == "fuerza_bruta" and fila["estado"] == "timeout"
        ]
        if timeouts:
            n_to = int(timeouts[0]["tamano_n"])
            ax.axvline(n_to, color="#dc2626", linestyle=":", linewidth=1.3, alpha=0.75)
            ax.annotate(
                f"Timeout Fuerza Bruta\n(n={n_to}, >{TIMEOUT_S:g} s)",
                xy=(n_to, ax.get_ylim()[1] * 0.12),
                xytext=(n_to * 1.15, ax.get_ylim()[1] * 0.06),
                fontsize=8.5,
                color="#991b1b",
                arrowprops={"arrowstyle": "->", "color": "#dc2626", "lw": 1.0},
            )

    ax.legend(loc="upper left", frameon=True, facecolor="#ffffff", edgecolor="#e2e8f0", fontsize=8.5)


def generar_graficas(
    ruta_csv: Path | str = RUTA_CSV_DEFECTO,
    directorio_salida: Path | str = DIR_GRAFICAS_DEFECTO,
) -> list[Path]:
    """Genera las gráficas PNG de tiempo, memoria y comparativa combinada."""
    with Path(ruta_csv).open(encoding="utf-8-sig", newline="") as archivo:
        filas = list(csv.DictReader(archivo))
    if not filas:
        raise ValueError(f"El CSV no contiene resultados: {ruta_csv}")
    salida_dir = Path(directorio_salida)
    salida_dir.mkdir(parents=True, exist_ok=True)
    todos_n = sorted({int(fila["tamano_n"]) for fila in filas})

    archivos: list[Path] = []

    # 1. Tiempo vs. n
    fig_t, ax_t = plt.subplots(figsize=(8.0, 4.8), dpi=170)
    _graficar_metrica(
        ax_t,
        filas,
        "tiempo_mediana_ms",
        "Tiempo de ejecución vs. Tamaño de entrada (Mochila 0/1)",
        "Tiempo mediano por ejecución (ms, escala log)",
        todos_n,
        marcar_timeout=True,
    )
    fig_t.tight_layout()
    ruta_t = salida_dir / "tiempo_vs_n.png"
    fig_t.savefig(ruta_t, dpi=170)
    plt.close(fig_t)
    archivos.append(ruta_t)

    # 2. Memoria vs. n
    fig_m, ax_m = plt.subplots(figsize=(8.0, 4.8), dpi=170)
    _graficar_metrica(
        ax_m,
        filas,
        "memoria_pico_kib",
        "Consumo pico de memoria Python vs. Tamaño de entrada",
        "Memoria pico tracemalloc (KiB, escala log)",
        todos_n,
        marcar_timeout=False,
    )
    fig_m.tight_layout()
    ruta_m = salida_dir / "memoria_vs_n.png"
    fig_m.savefig(ruta_m, dpi=170)
    plt.close(fig_m)
    archivos.append(ruta_m)

    # 3. Gráfica combinada lado a lado
    fig_c, (ax_c1, ax_c2) = plt.subplots(1, 2, figsize=(12.2, 4.8), dpi=170)
    fig_c.suptitle("Escalabilidad comparativa — Mochila 0/1 (Integrante 2)", fontsize=13, fontweight="bold", color="#0f172a")
    _graficar_metrica(
        ax_c1,
        filas,
        "tiempo_mediana_ms",
        "Tiempo de ejecución",
        "Tiempo mediano (ms, escala log)",
        todos_n,
        marcar_timeout=True,
    )
    _graficar_metrica(
        ax_c2,
        filas,
        "memoria_pico_kib",
        "Pico de memoria Python",
        "Memoria pico (KiB, escala log)",
        todos_n,
        marcar_timeout=False,
    )
    fig_c.tight_layout()
    ruta_c = salida_dir / "comparativa_escalabilidad.png"
    fig_c.savefig(ruta_c, dpi=170)
    plt.close(fig_c)
    archivos.append(ruta_c)

    print(f"[OK] Gráficas generadas en {salida_dir}: {[p.name for p in archivos]}")
    return archivos


if __name__ == "__main__":
    generar_graficas()
