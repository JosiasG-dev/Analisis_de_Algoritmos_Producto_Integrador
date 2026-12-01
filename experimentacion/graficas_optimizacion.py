"""Visualización de la comparación antes y después con la serie registrada."""
import csv
from pathlib import Path

from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

from agente.agente_reglas import CSV_INCLUIDO

FIGURA_INCLUIDA = CSV_INCLUIDO.parent / "graficas" / "comparacion_dp.png"
BASE = "programacion_dinamica"
OPTIMIZADA = "programacion_dinamica_optimizada"


def cargar_pares(archivo):
    """Agrupa la serie por caso para presentar las dos mediciones lado a lado."""
    casos = {}
    with Path(archivo).open(encoding="utf-8-sig", newline="") as entrada:
        for fila in csv.DictReader(entrada):
            if fila["estado"] == "completada" and fila["estrategia"] in (BASE, OPTIMIZADA):
                casos.setdefault(fila["caso"], {})[fila["estrategia"]] = fila
    return {caso: (par[BASE], par[OPTIMIZADA]) for caso, par in casos.items()
            if BASE in par and OPTIMIZADA in par}


def dibujar_escalabilidad(pares, figura=None):
    """Grafica la familia holgada en función de n, con W creciente."""
    serie = sorted((par for caso, par in pares.items() if caso.startswith("holgada_")),
                   key=lambda par: int(par[0]["n"]))
    figura = figura or Figure(figsize=(9.8, 4.3), layout="constrained")
    figura.clear()
    figura.set_facecolor("#ffffff")
    figura.suptitle("Costo de resolver la mochila 0/1", color="#172c3d",
                    fontsize=15, fontweight="bold")
    objetos = [int(original["n"]) for original, _ in serie]
    for posicion, (titulo, campo, etiqueta) in enumerate((
        ("Tiempo de ejecución", "tiempo_ms", "Mediana por ejecución (ms)"),
        ("Pico de memoria Python", "memoria_kib", "Mediana de tres picos (KiB)"),
    ), 1):
        eje = figura.add_subplot(1, 2, posicion)
        eje.set_title(titulo, loc="left", fontsize=11, fontweight="bold", color="#172c3d")
        eje.set_xlabel("Número de paquetes (n)")
        eje.set_ylabel(etiqueta)
        eje.set_xscale("log", base=2)
        eje.set_yscale("log")
        eje.set_xticks(objetos)
        eje.xaxis.set_major_formatter(FuncFormatter(lambda valor, _: f"{valor:g}"))
        eje.grid(axis="y", which="major", color="#dce6ea", linewidth=.9)
        eje.tick_params(axis="both", colors="#3b5461", labelsize=9)
        for borde in ("top", "right"):
            eje.spines[borde].set_visible(False)
        for indice, nombre, color, marcador in (
            (0, "DP 2D (matriz)", "#2f4f6b", "o"),
            (1, "DP 1D + decisiones bytearray", "#00776e", "s"),
        ):
            eje.plot(objetos, [float(par[indice][campo]) for par in serie],
                     color=color, marker=marcador, linewidth=2, label=nombre)
        eje.legend(loc="upper left", frameon=False, fontsize=9)
    return figura


def exportar(archivo=CSV_INCLUIDO, salida=FIGURA_INCLUIDA):
    destino = Path(salida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    figura = dibujar_escalabilidad(cargar_pares(archivo))
    figura.supxlabel("Familia holgada · W aumenta con n · ejes logarítmicos",
                     color="#485f6d", fontsize=10)
    figura.savefig(destino, dpi=170)
    return destino
