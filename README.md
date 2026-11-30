# Mochila 0/1 · Sistema Comparativo de Optimización de Recursos

Proyecto integrador de **Análisis de Algoritmos (Opción B: Problema de la Mochila 0/1)**. Integra el trabajo de los **3 integrantes**: algoritmos exactos (Fuerza Bruta, Backtracking con poda y Programación Dinámica original y optimizada), experimentación comparativa con gráficas, sostenibilidad computacional con CodeCarbon, agente determinista basado en reglas y panel gráfico de escritorio.

## Estructura del proyecto

```text
Analisis_algoritmos/
├── algoritmos/
│   ├── __init__.py
│   ├── fuerza_bruta.py                      # Integrante 1: búsqueda exhaustiva O(n·2^n)
│   ├── backtracking.py                      # Integrante 2: Branch & Bound con poda O(2^n)
│   ├── programacion_dinamica.py             # Integrante 3: matriz 2D O(nW)
│   └── programacion_dinamica_optimizada.py  # Integrante 3: reducción de filas y capacidad O(mC)
├── experimentacion/
│   ├── __init__.py
│   ├── generador_datos.py                   # Integrante 2: instancias reproducibles (seed=42+n)
│   ├── experimentos.py                      # Integrante 2: tiempo/memoria separados y timeout
│   └── graficas.py                          # Integrante 2: gráficas PNG en escala logarítmica
├── sostenibilidad/
│   ├── __init__.py
│   ├── estimacion_teorica.py                # Integrante 1: proxy operacional (FB, BT y DP)
│   └── sostenibilidad.py                    # Integrante 1: medición CodeCarbon por (estrategia, n)
├── agente/
│   ├── __init__.py
│   ├── agente_reglas.py                     # Integrante 3: reglas deterministas (SHA-256 + umbrales reales)
│   └── pruebas_agente.py                    # Integrante 3: escenarios normal, límite, inválido y umbrales
├── optimizacion/
│   ├── __init__.py
│   ├── comparar.py                          # Integrante 3: comparación antes/después DP
│   └── graficar.py                          # Integrante 3: gráfica comparacion_dp.png
├── resultados/
│   ├── graficas/
│   │   ├── tiempo_vs_n.png                  # Tiempo mediano vs. n (escala log)
│   │   ├── memoria_vs_n.png                 # Memoria pico vs. n (escala log)
│   │   └── comparativa_escalabilidad.png    # Panel comparativo combinado
│   ├── resultados.csv                       # Métricas comparativas de FB, BT y DP (n=5..100)
│   ├── emisiones.csv                        # Mediciones CodeCarbon de las 4 implementaciones
│   ├── optimizacion.csv                     # 16 filas medidas de DP original vs. optimizada
│   └── comparacion_dp.png                   # Gráfica de escalabilidad antes/después DP
├── tests/
│   ├── __init__.py
│   ├── test_fuerza_bruta.py                 # 20 pruebas unitarias de Fuerza Bruta
│   ├── test_backtracking.py                 # 20 pruebas unitarias y cruzadas de Backtracking
│   └── test_programacion_dinamica.py        # 6 suites de DP, optimización y concordancia cruzada
├── docs/
│   ├── Reporte_Final_Mochila01.md           # Reporte maestro integrado en Markdown
│   └── Reporte_Final_Mochila01.pdf          # Entregable final compilado en PDF
├── main.py                                  # Menú interactivo y CLI unificada del sistema
├── panel.py                                 # Aplicación de escritorio (Tkinter + Matplotlib)
├── Iniciar_panel.cmd                        # Lanzador de Windows para el panel
├── pytest.ini                               # Configuración unificada de pruebas (tests + agente)
└── requirements.txt                         # Dependencias: pytest, psutil, py-cpuinfo, codecarbon, matplotlib, pandas, numpy
```

## Instalación y entorno virtual

Desde la carpeta raíz del proyecto (Python 3.11 o posterior):

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Para abrir directamente el panel de escritorio en Windows, también puedes ejecutar `Iniciar_panel.cmd`.

## Ejecución rápida (Consola, CLI y GUI)

| Operación | Comando desde la raíz |
|---|---|
| Abrir menú interactivo unificado | `.\.venv\Scripts\python.exe main.py` |
| Abrir panel gráfico de escritorio | `.\.venv\Scripts\python.exe main.py --gui` |
| Resolver con Fuerza Bruta | `.\.venv\Scripts\python.exe main.py --accion fuerza_bruta` |
| Resolver con Backtracking | `.\.venv\Scripts\python.exe main.py --accion backtracking` |
| Resolver con DP original | `.\.venv\Scripts\python.exe main.py --accion base` |
| Resolver con DP optimizada | `.\.venv\Scripts\python.exe main.py --accion optimizada` |
| Comparar las 4 estrategias juntas | `.\.venv\Scripts\python.exe main.py --accion comparar` |
| Consultar agente (evidencia exacta) | `.\.venv\Scripts\python.exe main.py --accion agente --prioridad memoria` |
| Consultar agente (umbrales reales) | `.\.venv\Scripts\python.exe main.py --accion agente --umbrales --pesos "[5,500,10,600,15,700,20,800]" --valores "[10,20,30,40,50,60,70,80]" --capacidad 100` |
| Escenario límite del agente (`W=0`) | `.\.venv\Scripts\python.exe main.py --accion agente --capacidad 0` |
| Escenario inválido (`W=-1`) | `.\.venv\Scripts\python.exe main.py --accion agente --capacidad -1` |
| Ejecutar experimentos comparativos (I2) | `.\.venv\Scripts\python.exe main.py --accion experimentos` |
| Generar gráficas de escalabilidad (I2) | `.\.venv\Scripts\python.exe main.py --accion graficas_exp` |
| Repetir medición DP (CSV local) | `.\.venv\Scripts\python.exe main.py --accion medir` |
| Exportar gráfica DP desde un CSV | `.\.venv\Scripts\python.exe main.py --accion graficar --csv resultados/optimizacion.csv --salida resultados/comparacion_dp.png` |
| Medición de sostenibilidad (CodeCarbon) | `.\.venv\Scripts\python.exe main.py --accion sostenibilidad` |
| Tabla teórica de complejidad y energía | `.\.venv\Scripts\python.exe main.py --accion teoria` |

## Ejecución de todas las pruebas automatizadas

Con `pytest` (ejecuta las **55 pruebas** unitarias, de validación cruzada y del agente: 20 de `test_fuerza_bruta.py`, 20 de `test_backtracking.py`, 6 de `test_programacion_dinamica.py` y 9 de `pruebas_agente.py`):

```powershell
.\.venv\Scripts\pytest -v
```

Con `unittest` (15 pruebas de DP y Agente):

```powershell
.\.venv\Scripts\python.exe -m unittest -v tests.test_programacion_dinamica agente.pruebas_agente
```

## Contrato de datos obligatorio

Todas las funciones en `algoritmos/` comparten exactamente la misma firma y estructura de retorno:

- **Entradas:** `pesos: list[int]`, `valores: list[int]`, `capacidad: int` (enteros no booleanos, listas de igual longitud y capacidad entera no negativa $W \ge 0$).
  - **Dominio estándar de instancias reales:** emplea **pesos estrictamente positivos ($w_i \ge 1$)** y valores enteros no negativos ($v_i \ge 0$), conforme al contrato del equipo.
  - **Manejo del caso de borde $w_i = 0$:** `fuerza_bruta` y `backtracking` admiten $w_i = 0$ como caso de borde (rechazando únicamente $w_i < 0$), mientras que `programacion_dinamica`, `programacion_dinamica_optimizada` y `agente_reglas` exigen estrictamente $w_i \ge 1$ lanzando `ValueError` si algún peso es $\le 0$.
- **Salida:**
  ```python
  {
      "beneficio_maximo": int,
      "peso_total": int,
      "objetos_seleccionados": list[int]  # índices base 0 ordenados ascendentemente
  }
  ```

## Evidencia real del Agente Basado en Reglas

El agente (`agente/agente_reglas.py`) opera 100 % sin conexión ni modelos de lenguaje:
1. **Modo estricto (`permitir_umbrales=False`):** exige coincidencia exacta de huella SHA-256 (`instancia_id`) en `resultados/optimizacion.csv`, valida serie única y óptimo de referencia, aplica presupuestos (`--max-ms`, `--max-kib`) y ordena por `tiempo` o `memoria`.
2. **Modo por umbrales reales (`--umbrales` o `recomendar_sistema`):** ante instancias nuevas sin huella exacta, aplica reglas explícitas `if/elif/else` calibradas con las métricas reales leídas de `resultados/optimizacion.csv`, `resultados/resultados.csv` (incluyendo `backtracking`) y `resultados/emisiones.csv`.
