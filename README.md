# Mochila 0/1 — Producto Integrador

Proyecto de **Análisis de Algoritmos, Opción B**. Compara fuerza bruta, backtracking, programación dinámica 2D y optimizada, además de la heurística voraz. Registra tiempo, memoria, calidad y estimaciones de CodeCarbon.

## Requisitos y entorno medido

- Python **3.11 o posterior**; probado en Python **3.15.2**.
- Dependencias directas: `pytest`, `psutil`, `py-cpuinfo`, `codecarbon`, `matplotlib` y `reportlab`.
- `psutil` y `py-cpuinfo` permiten registrar RAM total, núcleos físicos y modelo de CPU; `platform` y `os` no ofrecen esos tres datos de forma portable.

Los CSV incluidos se regeneraron en **AMD Ryzen 5 220 w/ Radeon 740M Graphics (6 núcleos físicos / 12 lógicos), 15.18 GB RAM, Windows 11 (Build 10.0.26300), Python 3.15.2**. Cada CSV registra CPU, RAM, sistema operativo y versión de Python.

## Estructura

```text
Analisis_algoritmos/
├── algoritmos/
│   ├── __init__.py
│   ├── backtracking.py
│   ├── fuerza_bruta.py
│   ├── programacion_dinamica.py
│   ├── programacion_dinamica_optimizada.py
│   └── voraz.py
├── agente/
│   ├── __init__.py
│   └── agente_reglas.py
├── documentacion/
│   ├── Reporte_Final_Mochila01.docx
│   ├── Reporte_Final_Mochila01.md
│   ├── Reporte_Final_Mochila01.pdf
│   ├── generar_pdf.py
│   └── presentacion/README.md
├── experimentacion/
│   ├── __init__.py
│   ├── configuracion.py
│   ├── experimentos.py
│   ├── generador_datos.py
│   ├── graficas.py
│   ├── graficas_optimizacion.py
│   └── optimizacion.py
├── resultados/
│   ├── emisiones.csv
│   ├── optimizacion.csv
│   ├── resultados.csv
│   └── graficas/
│       ├── comparacion_dp.png
│       ├── comparativa_escalabilidad.png
│       ├── memoria_vs_n.png
│       └── tiempo_vs_n.png
├── sostenibilidad/
│   ├── __init__.py
│   ├── estimacion_teorica.py
│   └── sostenibilidad.py
├── tests/
│   ├── __init__.py
│   ├── test_agente.py
│   ├── test_backtracking.py
│   ├── test_fuerza_bruta.py
│   ├── test_main.py
│   ├── test_programacion_dinamica.py
│   ├── test_programacion_dinamica_optimizada.py
│   └── test_voraz.py
├── .gitignore
├── main.py
├── pytest.ini
├── README.md
└── requirements.txt
```

El DOCX existente se conserva como complemento; el Markdown es la única fuente editable del reporte y el PDF se genera desde esa fuente. `documentacion/presentacion/` está reservado para `Presentacion_Final`; el archivo todavía no se ha proporcionado.

## Instalación

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
```

### Linux o macOS (bash/zsh)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

## Contrato de algoritmos

La firma de resolución es `fn(pesos, valores, capacidad)` y el resultado contiene `beneficio_maximo`, `peso_total` y `objetos_seleccionados` (índices base 0 ascendentes). Fuerza bruta y backtracking admiten pesos cero; DP, DP optimizada, agente y voraz requieren `peso >= 1`. Todos requieren valores no negativos y capacidad entera no negativa.

Voraz ordena por razón valor/peso y es una **heurística no óptima**. `optimalidad_pct` en `resultados.csv` permite comparar su calidad con el óptimo de DP.

## Ejecutar la CLI

Sin `--accion`, `main.py` abre el menú interactivo. Las opciones de CLI siguientes se ejecutan desde la raíz. En Windows usa la columna PowerShell; en Linux/macOS activa primero el entorno y usa la columna bash/zsh.

| Acción | Windows (PowerShell) | Linux/macOS (bash/zsh) |
|---|---|---|
| Fuerza bruta | `.\.venv\Scripts\python.exe main.py --accion fuerza_bruta` | `python main.py --accion fuerza_bruta` |
| Backtracking | `.\.venv\Scripts\python.exe main.py --accion backtracking` | `python main.py --accion backtracking` |
| DP 2D | `.\.venv\Scripts\python.exe main.py --accion base` | `python main.py --accion base` |
| DP optimizada | `.\.venv\Scripts\python.exe main.py --accion optimizada` | `python main.py --accion optimizada` |
| Voraz | `.\.venv\Scripts\python.exe main.py --accion voraz` | `python main.py --accion voraz` |
| Comparar algoritmos | `.\.venv\Scripts\python.exe main.py --accion comparar` | `python main.py --accion comparar` |
| Agente | `.\.venv\Scripts\python.exe main.py --accion agente --umbrales` | `python main.py --accion agente --umbrales` |
| Medir DP antes/después | `.\.venv\Scripts\python.exe main.py --accion medir` | `python main.py --accion medir` |
| Graficar DP antes/después | `.\.venv\Scripts\python.exe main.py --accion graficar` | `python main.py --accion graficar` |
| Experimentos | `.\.venv\Scripts\python.exe main.py --accion experimentos` | `python main.py --accion experimentos` |
| Gráficas experimentales | `.\.venv\Scripts\python.exe main.py --accion graficas_exp` | `python main.py --accion graficas_exp` |
| CodeCarbon | `.\.venv\Scripts\python.exe main.py --accion sostenibilidad` | `python main.py --accion sostenibilidad` |
| Tabla teórica | `.\.venv\Scripts\python.exe main.py --accion teoria` | `python main.py --accion teoria` |
| Regeneración completa | `.\.venv\Scripts\python.exe main.py --accion todo` | `python main.py --accion todo` |

Para proporcionar una instancia, agrega `--pesos "[2,3,4,5]" --valores "[30,40,50,60]" --capacidad 5` a una acción de resolución. El agente acepta `--prioridad tiempo|memoria`, `--max-ms`, `--max-kib` y `--csv`.

## Regenerar resultados y reporte

El timeout duro único es **10 segundos**, definido en `experimentacion/configuracion.py`. Los tamaños predeterminados son `5, 10, 15, 20, 25, 30, 50, 100, 200 y 500`, con semilla base 42. La fuerza bruta registra el timeout medido y marca como omitidos los tamaños posteriores.

`--accion todo` vuelve a ejecutar experimentos, medición DP, CodeCarbon y las gráficas, y sobrescribe los CSV/PNG de `resultados/`. Las mediciones dependen del hardware. Si se ejecuta en otra máquina, revisa y actualiza las cifras de `documentacion/Reporte_Final_Mochila01.md` con los nuevos CSV antes de regenerar el PDF.

Para regenerar el PDF desde el Markdown:

```powershell
.\.venv\Scripts\python.exe documentacion\generar_pdf.py
```

```bash
python documentacion/generar_pdf.py
```

`pytest.ini` descubre las pruebas únicamente en `tests/`. `requirements.txt` contiene las dependencias externas importadas directamente por el proyecto y las pruebas; CSV y estadísticas usan la biblioteca estándar.
