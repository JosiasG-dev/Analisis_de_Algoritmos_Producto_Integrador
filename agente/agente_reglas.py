"""
Módulo de agente determinista basado en reglas (sin internet ni IA generativa).

Integrante 3 — Recomendación algorítmica sustentada exclusivamente en métricas
reales medidas en los CSV del sistema (`resultados/optimizacion.csv`,
`resultados/resultados.csv` y `resultados/emisiones.csv`).
"""
import csv
import hashlib
import json
import math
from pathlib import Path

from algoritmos.programacion_dinamica import validar_entrada

RAIZ_PROYECTO = Path(__file__).resolve().parents[1]
CSV_INCLUIDO = RAIZ_PROYECTO / "resultados" / "optimizacion.csv"
CSV_RESULTADOS = RAIZ_PROYECTO / "resultados" / "resultados.csv"
CSV_EMISIONES = RAIZ_PROYECTO / "resultados" / "emisiones.csv"
CAMPOS = {
    "serie", "instancia_id", "n", "capacidad", "estrategia", "estado",
    "tiempo_ms", "memoria_kib", "beneficio", "optimo_referencia",
}


def huella(pesos: list[int], valores: list[int], capacidad: int) -> str:
    """Calcula la huella SHA-256 exacta de una instancia (pesos, valores, capacidad)."""
    datos = json.dumps([pesos, valores, capacidad], separators=(",", ":"))
    return hashlib.sha256(datos.encode("ascii")).hexdigest()


def numero_no_negativo(valor, nombre: str) -> float:
    """Valida que un presupuesto numérico sea finito y no negativo."""
    if isinstance(valor, bool):
        raise ValueError(f"{nombre} debe ser un número finito no negativo.")
    numero = float(valor)
    if not math.isfinite(numero) or numero < 0:
        raise ValueError(f"{nombre} debe ser un número finito no negativo.")
    return numero


def _cargar_csv_opcional(archivo: Path | None) -> list[dict]:
    """Lee un CSV si existe; devuelve lista vacía en caso contrario."""
    if archivo is None or not Path(archivo).exists():
        return []
    with Path(archivo).open(encoding="utf-8-sig", newline="") as fuente:
        return list(csv.DictReader(fuente))


def _cargar_filas_optimizacion(archivo: Path) -> list[dict]:
    """Lee y valida las columnas obligatorias del CSV de optimización."""
    filas = []
    with Path(archivo).open(encoding="utf-8-sig", newline="") as fuente:
        lector = csv.DictReader(fuente)
        if not CAMPOS.issubset(lector.fieldnames or []):
            raise ValueError("El CSV carece de columnas obligatorias. Consulta el README.")
        for fila in lector:
            filas.append(fila)
    return filas


def _fila_mas_cercana(filas: list[dict], campo_n: str, n_objetivo: int) -> dict | None:
    """Devuelve la fila medida cuyo tamaño n es más cercano al tamaño solicitado."""
    if not filas:
        return None
    return min(filas, key=lambda f: (abs(int(f[campo_n]) - n_objetivo), int(f[campo_n])))


def _recomendar_por_umbrales_reales(
    pesos: list[int],
    valores: list[int],
    capacidad: int,
    filas_opt: list[dict],
    filas_res: list[dict],
    filas_emi: list[dict],
    prioridad: str,
    limite_t: float,
    limite_m: float,
) -> dict:
    """
    Aplica reglas explícitas if/elif/else calibradas exclusivamente con las
    métricas reales leídas de optimizacion.csv, resultados.csv y emisiones.csv
    cuando no existe coincidencia exacta de huella SHA-256.
    """
    n = len(pesos)
    contexto = f"n={n}, W={capacidad}"
    completadas_opt = [f for f in filas_opt if f.get("estado") == "completada"]
    if not completadas_opt:
        return {
            "estrategia": None,
            "explicacion": f"{contexto}. No hay filas completadas en la evidencia para calibrar reglas.",
        }

    # Propiedades estructurales de la instancia
    factibles = [i for i, peso in enumerate(pesos) if peso <= capacidad]
    m = len(factibles)
    capacidad_efectiva = min(capacidad, sum(pesos[i] for i in factibles))
    celdas_orig = (n + 1) * (capacidad + 1)
    celdas_opt = (m + 1) * (capacidad_efectiva + 1)

    dp_orig = [f for f in completadas_opt if f.get("estrategia") == "programacion_dinamica"]
    dp_opt = [f for f in completadas_opt if f.get("estrategia") == "programacion_dinamica_optimizada"]

    # Métricas reales del experimento comparativo (resultados/resultados.csv)
    completadas_res = [f for f in filas_res if f.get("estado") == "completada"]
    bt_res = [f for f in completadas_res if f.get("estrategia") == "backtracking"]
    dp_res = [f for f in completadas_res if f.get("estrategia") == "programacion_dinamica"]

    # Métricas reales de sostenibilidad (resultados/emisiones.csv)
    fb_emi = [
        f for f in filas_emi
        if f.get("estado", "completada") == "completada"
        and f.get("estrategia", "fuerza_bruta") == "fuerza_bruta"
    ]
    campo_n_emi = "n" if (fb_emi and "n" in fb_emi[0]) else "tamano_n"
    campo_t_emi = "duracion_promedio_s" if (fb_emi and "duracion_promedio_s" in fb_emi[0]) else "tiempo_promedio_s"
    fb_cercana = _fila_mas_cercana(fb_emi, campo_n_emi, n) if fb_emi else None

    nota_fb = ""
    if fb_cercana is not None and fb_cercana.get(campo_t_emi):
        n_fb = int(fb_cercana[campo_n_emi])
        t_fb_ms = float(fb_cercana[campo_t_emi]) * 1000.0
        co2_fb_g = float(fb_cercana["emisiones_promedio_g"])
        nota_fb = (
            f" Referencia Fuerza Bruta (n={n_fb} en emisiones.csv): "
            f"{t_fb_ms:.4g} ms y {co2_fb_g:.4g} g CO2eq por ejecución."
        )

    # Regla R1: Caso límite (capacidad cero o lista vacía)
    if capacidad == 0 or n == 0:
        ref_lim = next((f for f in dp_orig if int(f["capacidad"]) == 0), _fila_mas_cercana(dp_orig, "n", n))
        t_ref = float(ref_lim["tiempo_ms"])
        m_ref = float(ref_lim["memoria_kib"])
        if t_ref <= limite_t and m_ref <= limite_m:
            return {
                "estrategia": "programacion_dinamica",
                "explicacion": (
                    f"{contexto}. Regla de caso límite: sin capacidad o paquetes, "
                    f"programacion_dinamica retorna de inmediato tras validar "
                    f"(referencia medida: {t_ref:.5g} ms y {m_ref:.4g} KiB en optimizacion.csv), "
                    f"evitando el recorrido de filtrado de la versión optimizada."
                ),
            }
        return {
            "estrategia": None,
            "explicacion": (
                f"{contexto}. La referencia medida más cercana ({t_ref:.5g} ms, {m_ref:.4g} KiB) "
                f"excede los límites solicitados ({limite_t:g} ms, {limite_m:g} KiB)."
            ),
        }

    # El límite se deriva de las capacidades observadas en los CSV, no de un corte fijo.
    # Regla R2: Capacidad efectiva superior a la mayor W medida en DP.
    max_w_dp = max(
        [int(f["capacidad"]) for f in dp_orig] + [int(f["capacidad"]) for f in dp_res],
        default=0,
    )
    if capacidad_efectiva > max_w_dp:
        if n <= 12 and fb_cercana is not None and fb_cercana.get(campo_t_emi):
            t_fb_ms = float(fb_cercana[campo_t_emi]) * 1000.0
            if t_fb_ms <= limite_t:
                return {
                    "estrategia": "fuerza_bruta",
                    "explicacion": (
                        f"{contexto}. Regla de capacidad elevada con n pequeño: W efectiva ({capacidad_efectiva}) "
                        f"supera la mayor capacidad medida en DP ({max_w_dp}), mientras fuerza_bruta mantiene "
                        f"espacio auxiliar O(n).{nota_fb}"
                    ),
                }
        if bt_res:
            bt_ref = _fila_mas_cercana(bt_res, "tamano_n", n)
            t_bt = float(bt_ref["tiempo_mediana_ms"])
            m_bt = float(bt_ref["memoria_pico_kib"])
            if t_bt <= limite_t and m_bt <= limite_m:
                return {
                    "estrategia": "backtracking",
                    "explicacion": (
                        f"{contexto}. Regla de capacidad elevada (W efectiva={capacidad_efectiva} > {max_w_dp}): "
                        f"backtracking evita construir matrices O(nW) manteniendo espacio O(n). "
                        f"Referencia en resultados.csv (n={bt_ref['tamano_n']}): {t_bt:.4g} ms y {m_bt:.4g} KiB."
                    ),
                }

    # Regla R3: Reducción efectiva de matriz DP (paquetes inviables o capacidad holgada)
    if (m < n or capacidad_efectiva < capacidad) and dp_opt:
        holgadas_opt = [f for f in dp_opt if str(f.get("caso", "")).startswith("holgada_")]
        ref_opt = _fila_mas_cercana(holgadas_opt or dp_opt, "n", n)
        t_ref = float(ref_opt["tiempo_ms"])
        m_ref = float(ref_opt["memoria_kib"])
        mej_t = float(ref_opt.get("mejora_tiempo_pct", 0.0) or 0.0)
        mej_m = float(ref_opt.get("mejora_memoria_pct", 0.0) or 0.0)
        reduccion_celdas = 100.0 * (1.0 - (celdas_opt / celdas_orig))

        if n >= 8 or reduccion_celdas >= 20.0:
            if t_ref <= limite_t and m_ref <= limite_m:
                return {
                    "estrategia": "programacion_dinamica_optimizada",
                    "explicacion": (
                        f"{contexto}. Regla de reducción de matriz ({m}/{n} paquetes factibles, "
                        f"W efectiva={capacidad_efectiva}, reducción teórica de {reduccion_celdas:.1f} % de celdas): "
                        f"se recomienda programacion_dinamica_optimizada. En el caso comparable "
                        f"'{ref_opt.get('caso')}' (n={ref_opt['n']}), obtuvo {t_ref:.5g} ms y {m_ref:.4g} KiB "
                        f"(mejora medida de {mej_t:.2f} % en tiempo y {mej_m:.2f} % en memoria).{nota_fb}"
                    ),
                }

    # Regla R4: Comparación multi-estrategia con resultados.csv (Backtracking vs DP vs Fuerza Bruta)
    if bt_res and dp_res and (n >= 15 or (prioridad == "memoria" and n >= 10)):
        bt_ref = _fila_mas_cercana(bt_res, "tamano_n", n)
        dp_ref = _fila_mas_cercana(dp_res, "tamano_n", n)
        t_bt = float(bt_ref["tiempo_mediana_ms"])
        m_bt = float(bt_ref["memoria_pico_kib"])
        t_dp = float(dp_ref["tiempo_mediana_ms"])
        m_dp = float(dp_ref["memoria_pico_kib"])

        bt_gana_tiempo = prioridad == "tiempo" and t_bt < t_dp
        bt_gana_memoria = prioridad == "memoria" and m_bt < m_dp
        if (bt_gana_tiempo or bt_gana_memoria) and t_bt <= limite_t and m_bt <= limite_m:
            return {
                "estrategia": "backtracking",
                "explicacion": (
                    f"{contexto}. Regla basada en resultados.csv (prioridad {prioridad}): "
                    f"para n={bt_ref['tamano_n']} comparable, backtracking midió {t_bt:.4g} ms y "
                    f"{m_bt:.4g} KiB frente a {t_dp:.4g} ms y {m_dp:.4g} KiB de programacion_dinamica "
                    f"(mientras fuerza_bruta es inviable desde n=25 por timeout).{nota_fb}"
                ),
            }

    # Regla R5: Carga ajustada o pequeña (n < 15) sin reducción significativa de tabla
    ajustadas_orig = [
        f for f in dp_orig
        if str(f.get("caso", "")) in ("normal", "ajustada_32") or int(f["capacidad"]) > 0
    ]
    ref_orig = _fila_mas_cercana(ajustadas_orig or dp_orig, "n", n)
    t_ref = float(ref_orig["tiempo_ms"])
    m_ref = float(ref_orig["memoria_kib"])
    if t_ref <= limite_t and m_ref <= limite_m:
        return {
            "estrategia": "programacion_dinamica",
            "explicacion": (
                f"{contexto}. Regla de carga ajustada (prioridad {prioridad}, {m}/{n} factibles, "
                f"W efectiva={capacidad_efectiva}): al no reducirse la tabla, programacion_dinamica "
                f"evita la sobrecarga de filtrado. Referencia comparable '{ref_orig.get('caso')}' "
                f"(n={ref_orig['n']}): {t_ref:.5g} ms y {m_ref:.4g} KiB.{nota_fb}"
            ),
        }

    return {
        "estrategia": None,
        "explicacion": (
            f"{contexto}. Ninguna estrategia cumple los presupuestos solicitados "
            f"({limite_t:g} ms, {limite_m:g} KiB) según las referencias comparables medidas."
        ),
    }


def recomendar(
    pesos: list[int],
    valores: list[int],
    capacidad: int,
    archivo: Path | str = CSV_INCLUIDO,
    *,
    prioridad: str = "tiempo",
    max_ms: float | None = None,
    max_kib: float | None = None,
    permitir_umbrales: bool = False,
    archivo_resultados: Path | str | None = CSV_RESULTADOS,
    archivo_emisiones: Path | str | None = CSV_EMISIONES,
) -> dict:
    """
    Filtra evidencia comparable y óptima; devuelve estrategia y explicación.

    Exige pesos enteros positivos (w_i >= 1), valores >= 0 y capacidad >= 0
    (mismo dominio estricto que `programacion_dinamica` y
    `programacion_dinamica_optimizada`; `fuerza_bruta` y `backtracking`
    también admiten el borde w_i == 0).

    - Con `permitir_umbrales=False` (predeterminado): exige coincidencia exacta de
      huella SHA-256 en `archivo` para garantizar evidencia idéntica de instancia.
    - Con `permitir_umbrales=True`: si no hay huella exacta, aplica reglas explícitas
      if/elif/else calibradas con las métricas reales medidas en `archivo`
      (`optimizacion.csv`), `archivo_resultados` (`resultados.csv`) y
      `archivo_emisiones` (`emisiones.csv`).
    """
    validar_entrada(pesos, valores, capacidad)
    if prioridad not in {"tiempo", "memoria"}:
        raise ValueError("Elige tiempo o memoria como prioridad.")
    limite_t = math.inf if max_ms is None else numero_no_negativo(max_ms, "Tiempo")
    limite_m = math.inf if max_kib is None else numero_no_negativo(max_kib, "Memoria")

    identificador = huella(pesos, valores, capacidad)
    contexto = f"n={len(pesos)}, W={capacidad}"
    medidas = []
    series, referencias, nombres = set(), set(), set()

    filas_csv = _cargar_filas_optimizacion(Path(archivo))
    for fila in filas_csv:
        if fila["instancia_id"] != identificador or fila["estado"] != "completada":
            continue
        if int(fila["n"]) != len(pesos) or int(fila["capacidad"]) != capacidad:
            raise ValueError("Los metadatos de la instancia contradicen su huella.")
        nombre = (fila["estrategia"] or "").strip()
        serie = (fila["serie"] or "").strip()
        if not nombre or not serie or nombre in nombres:
            raise ValueError("Se requiere una serie y una fila resumida por estrategia.")
        nombres.add(nombre)
        series.add(serie)
        referencia, beneficio = int(fila["optimo_referencia"]), int(fila["beneficio"])
        if not 0 <= beneficio <= referencia:
            raise ValueError("Beneficio o referencia contradictorios.")
        referencias.add(referencia)
        tiempo = numero_no_negativo(fila["tiempo_ms"], "Tiempo medido")
        memoria = numero_no_negativo(fila["memoria_kib"], "Memoria medida")
        if beneficio == referencia and tiempo <= limite_t and memoria <= limite_m:
            medidas.append((tiempo, memoria, nombre))

    if len(series) > 1 or len(referencias) > 1:
        raise ValueError("La comparación requiere la misma serie y el mismo óptimo.")

    if not nombres:
        if permitir_umbrales:
            filas_res = _cargar_csv_opcional(Path(archivo_resultados) if archivo_resultados else None)
            filas_emi = _cargar_csv_opcional(Path(archivo_emisiones) if archivo_emisiones else None)
            return _recomendar_por_umbrales_reales(
                pesos, valores, capacidad, filas_csv, filas_res, filas_emi,
                prioridad, limite_t, limite_m,
            )
        return {
            "estrategia": None,
            "explicacion": f"{contexto}. Sin mediciones completadas para esta entrada exacta.",
        }

    if not medidas:
        return {
            "estrategia": None,
            "explicacion": (
                f"{contexto}. Ninguna de las {len(nombres)} estrategias medidas alcanzó "
                f"el óptimo dentro de los límites de {limite_t:g} ms y {limite_m:g} KiB."
            ),
        }

    if prioridad == "tiempo":
        tiempo, memoria, nombre = min(medidas)
    else:
        tiempo, memoria, nombre = min(medidas, key=lambda m: (m[1], m[0], m[2]))

    return {
        "estrategia": nombre,
        "explicacion": (
            f"{contexto}. Se recomienda {nombre} por menor {prioridad} entre "
            f"{len(medidas)} opciones viables de {len(nombres)} medidas. "
            f"Tiempo mediano {tiempo:.6g} ms, pico mediano {memoria:.6g} KiB y "
            f"beneficio {next(iter(referencias))} igual al óptimo verificado."
        ),
    }


def recomendar_sistema(
    pesos: list[int],
    valores: list[int],
    capacidad: int,
    archivo: Path | str = CSV_INCLUIDO,
    *,
    prioridad: str = "tiempo",
    max_ms: float | None = None,
    max_kib: float | None = None,
    archivo_resultados: Path | str | None = CSV_RESULTADOS,
    archivo_emisiones: Path | str | None = CSV_EMISIONES,
) -> dict:
    """Atajo de integración del sistema que habilita reglas por umbrales reales."""
    return recomendar(
        pesos,
        valores,
        capacidad,
        archivo,
        prioridad=prioridad,
        max_ms=max_ms,
        max_kib=max_kib,
        permitir_umbrales=True,
        archivo_resultados=archivo_resultados,
        archivo_emisiones=archivo_emisiones,
    )
