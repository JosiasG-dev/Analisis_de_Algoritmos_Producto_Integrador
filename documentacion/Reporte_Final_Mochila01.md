# Producto Integrador: Mochila 0/1

| Campo | Información |
|---|---|
| **Materia** | Análisis de Algoritmos |
| **Institución** | Universidad Autónoma de Tamaulipas |
| **Semestre** | 26-3 |
| **Profesor(es)** | [COMPLETAR: nombre(s) del/de los profesor(es)] |
| **Integrantes** | [COMPLETAR: nombres de cada integrante] |
| **Problemática** | Opción B: asignación de recursos limitados mediante el Problema de la Mochila 0/1 |
| **Repositorio** | https://github.com/JosiasG-dev/Analisis_de_Algoritmos_Producto_Integrador |
| **Fecha** | 2026-11-30 |

## 1. Introducción

La Mochila 0/1 modela la selección de objetos indivisibles con pesos y beneficios enteros. El objetivo es maximizar el beneficio total sin superar la capacidad. Este proyecto implementa estrategias exactas —fuerza bruta, backtracking y programación dinámica— y una heurística voraz no óptima, y compara tiempo, memoria, calidad de solución y estimaciones de CodeCarbon.

## 2. Modelo y contrato de datos

Una instancia contiene `pesos`, `valores` y `capacidad`. Cada algoritmo devuelve:

```python
{
    "beneficio_maximo": int,
    "peso_total": int,
    "objetos_seleccionados": list[int],  # índices base 0, ordenados ascendentemente
}
```

La capacidad debe ser un entero no negativo; las listas deben tener igual longitud y contener enteros válidos. **Dominio de pesos:** fuerza bruta y backtracking admiten pesos cero; programación dinámica, su variante optimizada, el agente y la heurística voraz requieren `peso >= 1`. Los valores deben ser no negativos.

## 3. Estrategias y complejidad

| Estrategia | Garantía | Tiempo | Espacio auxiliar |
|---|---|---|---|
| Fuerza bruta | Óptima | `O(n · 2^n)` | `O(n)` |
| Backtracking con poda | Óptima; peor caso exponencial | `O(2^n)` nodos, además de las cotas | `O(n)` |
| Programación dinámica 2D | Óptima | `O(nW)` | `O(nW)` |
| Programación dinámica optimizada | Óptima | `O(mC)` | `O(C + mC)` bytes/celdas |
| Voraz por razón valor/peso | **Heurística, no óptima** | `O(n log n)` | `O(n)` |

En DP optimizada se descartan los objetos con peso superior a `W` y se usa `C = min(W, suma de los pesos factibles)`. El beneficio se calcula con un vector 1D de `C + 1` elementos recorrido de mayor a menor. Para reconstruir la selección exacta se guarda un `bytearray(C + 1)` por cada objeto factible: el vector DP ocupa `O(C)` referencias y las decisiones `O(mC)` bytes, además del espacio de entrada. Sin reconstrucción bastaría el vector `O(C)`.

La reconstrucción usa decisiones estrictas de inclusión (`incluir > excluir`), por lo que un empate conserva la exclusión del objeto procesado más recientemente. Los índices devueltos se ordenan de forma ascendente.

## 4. Implementación, reproducibilidad y optimización de memoria

### 4.1 Estructura final del repositorio

El árbol refleja los archivos versionados del proyecto; los artefactos generados localmente y el entorno virtual no forman parte del árbol:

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
│   ├── Reporte_Final_Mochila01.docx       # complemento conservado
│   ├── Reporte_Final_Mochila01.md         # fuente del reporte
│   ├── Reporte_Final_Mochila01.pdf        # PDF regenerable desde Markdown
│   ├── generar_pdf.py
│   └── presentacion/README.md
├── experimentacion/
│   ├── __init__.py
│   ├── configuracion.py                  # timeout compartido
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

Python probado: **3.15.2**. La implementación requiere Python 3.11 o posterior. El timeout duro único es **10 segundos**, definido en `experimentacion/configuracion.py` y compartido por los experimentos y CodeCarbon. Los tamaños predeterminados son `5, 10, 15, 20, 25, 30, 50, 100, 200, 500`; se generan con semilla base 42 y semilla efectiva `42 + n`.

Se conservan `psutil` y `py-cpuinfo` porque `platform` y `os` no ofrecen de forma portable el modelo de CPU, los núcleos físicos y la RAM total que registran los CSV.

### 4.2 Medición real de memoria DP antes y después

`experimentacion/optimizacion.py` compara la DP 2D original con la versión 1D y comprueba la solución contra el óptimo conocido de cada caso. El tiempo se mide con `perf_counter_ns`; la memoria pico de Python se mide por separado con `tracemalloc`. Las cifras siguientes son las medianas guardadas en `resultados/optimizacion.csv`. Las mejoras relativas se calculan respecto de la DP 2D; un valor negativo indica regresión.

| Caso | n / W | DP 2D (ms) | DP 1D (ms) | Cambio tiempo | DP 2D (KiB) | DP 1D (KiB) | Cambio memoria |
|---|---:|---:|---:|---:|---:|---:|---:|
| normal | 4 / 5 | 0.001954 | 0.002627 | -34.48 % | 1.328 | 1.395 | -5.00 % |
| límite | 4 / 0 | 0.000544 | 0.000635 | -16.58 % | 0.563 | 0.609 | -8.33 % |
| holgada_8 | 8 / 72 | 0.017264 | 0.008439 | 51.12 % | 6.539 | 1.949 | 70.19 % |
| holgada_16 | 16 / 141 | 0.061600 | 0.027867 | 54.76 % | 20.828 | 3.301 | 84.15 % |
| holgada_32 | 32 / 270 | 0.234700 | 0.096650 | 58.82 % | 72.898 | 6.531 | 91.04 % |
| holgada_64 | 64 / 576 | 0.961000 | 0.382700 | 60.18 % | 298.289 | 17.172 | 94.24 % |
| holgada_128 | 128 / 1149 | 5.055400 | 1.613100 | 68.09 % | 2624.578 | 60.695 | 97.69 % |
| ajustada_32 | 32 / 60 | 0.063809 | 0.070455 | -10.41 % | 18.695 | 6.891 | 63.14 % |

En casos pequeños, validar, filtrar y almacenar las decisiones puede costar más que la matriz 2D y producir una mejora nula o negativa en tiempo y memoria. En `ajustada_32` no se eliminan filas ni se reduce `C`, así que el tiempo aumenta 10.41 %; el vector 1D y el bitmap sí reducen el pico medido de memoria 63.14 %. En `holgada_128`, el pico baja de 2624.578 a 60.695 KiB. Las cifras son específicas de esta ejecución y este entorno.

## 5. Agente basado en reglas

`agente/agente_reglas.py` es determinista y no utiliza un modelo de lenguaje durante la ejecución. Puede recomendar una estrategia a partir de una huella SHA-256 medida o aplicar reglas calibradas con `resultados/optimizacion.csv`, `resultados/resultados.csv` y `resultados/emisiones.csv`. El límite de capacidad usado por la regla de DP no está fijado en el código: se deriva del máximo observado en las filas completadas de DP de los CSV de medición. La entrada se valida antes de consultar evidencia; si no existe una medición comparable, el agente se abstiene o explica el límite.

## 6. Experimentación y escalabilidad

Los experimentos usan las instancias reproducibles del generador. El tiempo se mide en un subproceso separado de `tracemalloc`; el timeout de 10 s se aplica a cada fase. En fuerza bruta se realiza una repetición desde `n >= 20`; para las otras filas se usan siete. Tras agotar el timeout en `n=25`, las mediciones posteriores de fuerza bruta se marcan `omitida_timeout`, no se presentan como ejecuciones medidas.

La tabla resume las filas de `resultados/resultados.csv`. Los tiempos son medianas en milisegundos, la memoria es el pico de Python en KiB y la calidad de voraz es `optimalidad_pct`. `—` indica que no hubo una medición completada.

| n | W | Óptimo DP | Fuerza bruta (estado; ms) | Backtracking (ms; KiB) | DP 2D (ms; KiB) | Voraz (ms; KiB; calidad) |
|---:|---:|---:|---|---:|---:|---|
| 5 | 31 | 195 | completada; 0.0145 | 0.0088; 2.6328 | 0.0098; 2.6484 | 0.0108; 1.4453; 100.0 % |
| 10 | 76 | 346 | completada; 0.5366 | 0.0159; 3.2031 | 0.0274; 8.1328 | 0.0435; 2.1172; 100.0 % |
| 15 | 110 | 656 | completada; 20.1220 | 0.0502; 3.7266 | 0.0630; 15.7266 | 0.0390; 2.9297; 100.0 % |
| 20 | 141 | 924 | completada; 691.5746 | 0.0698; 4.3203 | 0.0928; 25.4844 | 0.0535; 3.5703; 98.5931 % |
| 25 | 161 | 1187 | timeout; >10000 | 0.0834; 5.1016 | 0.2446; 39.1797 | 0.0686; 4.3516; 96.6302 % |
| 30 | 236 | 1220 | omitida_timeout; — | 0.0651; 5.5781 | 0.2585; 69.7578 | 0.0863; 5.1484; 96.3934 % |
| 50 | 439 | 2053 | omitida_timeout; — | 0.1238; 8.2422 | 0.8567; 334.5781 | 0.2036; 8.0859; 99.9026 % |
| 100 | 752 | 4486 | omitida_timeout; — | 0.3644; 15.3359 | 3.0006; 1754.2891 | 0.4253; 15.2891; 100.0 % |
| 200 | 1512 | 8546 | omitida_timeout; — | 1.4205; 27.4375 | 15.6905; 7617.4453 | 0.7760; 31.4141; 99.9883 % |
| 500 | 3626 | 21844 | omitida_timeout; — | 6.1946; 65.8672 | 108.5904; 49472.4297 | 2.3489; 81.4141; 100.0 % |

Voraz es rápido en las instancias grandes de esta batería, pero no conserva optimalidad: sus resultados medidos incluyen 98.5931 % en `n=20` y 96.3934 % en `n=30`. La calidad 100 % en otros tamaños no convierte la heurística en un algoritmo exacto.

![Tiempo mediano de ejecución por tamaño](../resultados/graficas/tiempo_vs_n.png)

![Memoria pico por tamaño](../resultados/graficas/memoria_vs_n.png)

![Comparación de escalabilidad](../resultados/graficas/comparativa_escalabilidad.png)

![DP 2D frente a DP optimizada](../resultados/graficas/comparacion_dp.png)

## 7. Sostenibilidad computacional

CodeCarbon se ejecutó en modo offline para México. Las cifras son estimaciones del modelo de CodeCarbon, no mediciones directas de energía por proceso. La tabla presenta `emisiones_promedio_g` por ejecución, de `resultados/emisiones.csv`; `—` representa timeout u omisión.

| n | W | Fuerza bruta (g/ejec.) | Backtracking | DP 2D | DP optimizada | Voraz |
|---:|---:|---:|---:|---:|---:|---:|
| 5 | 31 | 3.70440089e-08 | 2.11570415e-08 | 1.36993029e-08 | 1.68413003e-08 | 2.43117603e-08 |
| 10 | 76 | 1.21633067e-06 | 3.42158207e-08 | 6.47335942e-08 | 7.81382005e-08 | 5.54303413e-08 |
| 15 | 110 | 4.44543075e-05 | 9.47745381e-08 | 1.39245102e-07 | 1.73540478e-07 | 9.01159882e-08 |
| 20 | 141 | 1.76918313e-03 | 9.04316158e-08 | 2.60623592e-07 | 3.64847156e-07 | 1.30368614e-07 |
| 25 | 161 | — | 1.94024244e-07 | 3.53984493e-07 | 4.19625808e-07 | 1.63347167e-07 |
| 30 | 236 | — | 1.39882363e-07 | 6.15223628e-07 | 7.21568888e-07 | 2.02429690e-07 |
| 50 | 439 | — | 2.84557392e-07 | 2.04720045e-06 | 2.38397718e-06 | 3.86224819e-07 |
| 100 | 752 | — | 8.60026834e-07 | 7.92479944e-06 | 9.08526066e-06 | 9.26224201e-07 |
| 200 | 1512 | — | 3.23389618e-06 | 3.99279254e-05 | 3.60501842e-05 | 2.15617258e-06 |
| 500 | 3626 | — | 1.65465557e-05 | 2.66084925e-04 | 2.62940259e-04 | 6.56746050e-06 |

La tabla teórica usa los mismos tamaños y capacidades generadas que la batería de CodeCarbon. Para backtracking se informa su cota de peor caso `O(2^n)` y no se presenta una cota promedio no medida. Las cifras de `nW` y `n log n` son conteos de referencia de sus órdenes de crecimiento, no mediciones de energía.

| n | W | Referencia DP `nW` | Referencia voraz `n·ceil(log₂ n)` | Fuerza bruta / peor caso BT |
|---:|---:|---:|---:|---|
| 5 | 31 | 155 | 15 | `O(n·2ⁿ)` / `O(2ⁿ)` |
| 10 | 76 | 760 | 40 | `O(n·2ⁿ)` / `O(2ⁿ)` |
| 15 | 110 | 1650 | 60 | `O(n·2ⁿ)` / `O(2ⁿ)` |
| 20 | 141 | 2820 | 100 | `O(n·2ⁿ)` / `O(2ⁿ)` |
| 25 | 161 | 4025 | 125 | `O(n·2ⁿ)` / `O(2ⁿ)` |
| 30 | 236 | 7080 | 150 | `O(n·2ⁿ)` / `O(2ⁿ)` |
| 50 | 439 | 21950 | 300 | `O(n·2ⁿ)` / `O(2ⁿ)` |
| 100 | 752 | 75200 | 700 | `O(n·2ⁿ)` / `O(2ⁿ)` |
| 200 | 1512 | 302400 | 1600 | `O(n·2ⁿ)` / `O(2ⁿ)` |
| 500 | 3626 | 1813000 | 4500 | `O(n·2ⁿ)` / `O(2ⁿ)` |

## 8. Uso de inteligencia artificial

Se utilizó **Copilot SDK en VS Code** como asistencia de ingeniería para revisar los requisitos, modificar e integrar código y actualizar la documentación. La aplicación no utiliza IA generativa en tiempo de ejecución: el agente del proyecto es determinista. Los cambios se verificaron con la suite de pruebas, comparación cruzada de los algoritmos, mediciones reales de tiempo y `tracemalloc`, y validación de los metadatos de los CSV. Esta declaración coincide con la sección 9.1.

## 9. Limitaciones, ética y conclusiones

### 9.1 Limitaciones, ética y verificación

Las mediciones dependen de la máquina y del sistema operativo; `tracemalloc` refleja asignaciones de Python, no toda la memoria del proceso. CodeCarbon produce estimaciones modeladas, especialmente para ejecuciones breves. Backtracking conserva peor caso exponencial y voraz no garantiza el óptimo. Fuerza bruta excedió el timeout configurado en `n=25`; los tamaños posteriores se omitieron para esa estrategia.

Los valores de los objetos representan beneficios definidos por el modelo, no una valoración de necesidades humanas. Un uso real debería incorporar criterios de equidad, prioridades y restricciones adicionales, además de la capacidad.

La herramienta de IA y el propósito se describen en la sección 8. La verificación se realizó localmente: todas las pruebas pasaron, las soluciones se contrastaron con algoritmos exactos y los CSV regenerados registran el mismo CPU, RAM, sistema operativo y versión de Python.

### 9.2 Conclusiones individuales y general

- **Integrante 1:** [COMPLETAR por cada integrante: conclusión individual]
- **Integrante 2:** [COMPLETAR por cada integrante: conclusión individual]
- **Integrante 3:** [COMPLETAR por cada integrante: conclusión individual]

**Conclusión general:** en esta batería, las estrategias exactas y la heurística muestran costos y garantías diferentes. Backtracking resolvió la instancia de `n=500` en 6.1946 ms; la DP 2D tardó 108.5904 ms y alcanzó 49472.4297 KiB; voraz tardó 2.3489 ms, con calidad de 100 % en esa instancia, aunque obtuvo menos del óptimo en otros tamaños. La DP optimizada redujo de forma sustancial el pico de memoria en los casos holgados medidos, con sobrecosto temporal en los casos pequeños o ajustados. No existe una estrategia que domine todos los criterios y tamaños.

## 10. Referencias

1. Cormen, T. H., Leiserson, C. E., Rivest, R. L. y Stein, C. *Introduction to Algorithms*, 4.ª ed. MIT Press.
2. Martello, S. y Toth, P. *Knapsack Problems: Algorithms and Computer Implementations*. Wiley.
3. Python Software Foundation. [Documentación de la biblioteca estándar](https://docs.python.org/3/library/).
4. CodeCarbon. [Documentación y código del proyecto](https://github.com/mlco2/codecarbon).
5. ReportLab. [Documentación de ReportLab](https://www.reportlab.com/docs/reportlab-userguide.pdf).
