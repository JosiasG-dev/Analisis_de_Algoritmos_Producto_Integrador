# Sistema Comparativo de Algoritmos para el Problema de la Mochila 0/1 (Opción B)

**Producto Integrador Semestral · Análisis de Algoritmos · Semestre 26-3**

| Campo | Valor |
| :--- | :--- |
| **Materia** | Análisis de Algoritmos (Ingeniería en Sistemas Computacionales) |
| **Institución** | Universidad Autónoma de Tamaulipas |
| **Semestre** | 26-3 (Noviembre 2026) |
| **Profesor(es)** | Por registrar por el equipo antes de la entrega |
| **Integrantes** | Integrante 1 (Líder de Modelado, Fuerza Bruta y Sostenibilidad) · Integrante 2 (Backtracking, Experimentación y Gráficas) · Integrante 3 (Programación Dinámica, Optimización, Agente e Integración) |
| **Problemática Elegida** | Opción B — Asignación de recursos limitados (Problema de la Mochila 0/1) |
| **Repositorio** | https://github.com/JosiasG-dev/Analisis_de_Algoritmos_Producto_Integrador |
| **Entorno Principal** | Python 3.15.2 · Windows 11 (Build 10.0.26300) · AMD Ryzen 5 220 (6C/12T, 15.18 GB RAM) |
| **Fecha** | Noviembre 2026 |

---

## Tabla de Contenidos

1. [Sección 1 — Introducción y Contexto del Problema](#sección-1--introducción-y-contexto-del-problema)
2. [Sección 2 — Modelado Formal de la Problemática (Opción B)](#sección-2--modelado-formal-de-la-problemática-opción-b)
   - [2.1 Definición de entradas, salidas y restricciones](#21-definición-de-entradas-salidas-y-restricciones)
   - [2.2 Función objetivo](#22-función-objetivo)
   - [2.3 Estructuras de datos seleccionadas](#23-estructuras-de-datos-seleccionadas)
3. [Sección 3 — Estrategias Algorítmicas y Análisis Teórico](#sección-3--estrategias-algorítmicas-y-análisis-teórico)
   - [3.1 Estrategia Base: Fuerza Bruta (Exploración Exhaustiva)](#31-estrategia-base-fuerza-bruta-exploración-exhaustiva)
   - [3.2 Estrategia Unidad 2: Backtracking con Doble Poda (*Branch & Bound*)](#32-estrategia-unidad-2-backtracking-con-doble-poda-branch--bound)
   - [3.3 Estrategia Unidad 3: Programación Dinámica 2D y Matriz Reducida](#33-estrategia-unidad-3-programación-dinámica-2d-y-matriz-reducida)
   - [3.4 Tabla comparativa de complejidad temporal y espacial](#34-tabla-comparativa-de-complejidad-temporal-y-espacial)
4. [Sección 4 — Implementación y Optimización](#sección-4--implementación-y-optimización)
   - [4.1 Estructura del proyecto y reproducibilidad](#41-estructura-del-proyecto-y-reproducibilidad)
   - [4.2 Código fuente de las estrategias principales](#42-código-fuente-de-las-estrategias-principales)
   - [4.3 Optimización aplicada (Comparativa Antes vs. Después)](#43-optimización-aplicada-comparativa-antes-vs-después)
5. [Sección 5 — Módulo de Agente Basado en Reglas (Obligatorio)](#sección-5--módulo-de-agente-basado-en-reglas-obligatorio)
   - [5.1 Arquitectura y base de reglas explícitas](#51-arquitectura-y-base-de-reglas-explícitas)
   - [5.2 Pruebas de validación (Normal, Límite e Inválida)](#52-pruebas-de-validación-normal-límite-e-inválida)
6. [Sección 6 — Evaluación Experimental y Escalabilidad](#sección-6--evaluación-experimental-y-escalabilidad)
   - [6.1 Diseño del experimento y entorno de pruebas](#61-diseño-del-experimento-y-entorno-de-pruebas)
   - [6.2 Resultados de tiempo de ejecución, memoria y calidad de solución](#62-resultados-de-tiempo-de-ejecución-memoria-y-calidad-de-solución)
   - [6.3 Gráficas de escalabilidad y contraste crítico teoría–experimento](#63-gráficas-de-escalabilidad-y-contraste-crítico-teoríaexperimento)
7. [Sección 7 — Sostenibilidad Computacional (Green Algorithms)](#sección-7--sostenibilidad-computacional-green-algorithms)
   - [7.1 Medición real de emisiones con CodeCarbon](#71-medición-real-de-emisiones-con-codecarbon)
   - [7.2 Estimación teórica simplificada (Proxy de operaciones)](#72-estimación-téorica-simplificada-proxy-de-operaciones)
   - [7.3 Reflexión crítica sobre eficiencia energética](#73-reflexión-crítica-sobre-eficiencia-energética)
8. [Sección 8 — Módulo de IA Generativa (Opcional / Crédito Extra)](#sección-8--módulo-de-ia-generativa-opcional--crédito-extra)
9. [Sección 9 — Limitaciones, Ética Algorítmica y Conclusiones](#sección-9--limitaciones-ética-algorítmica-y-conclusiones)
   - [9.1 Limitaciones encontradas, ética algorítmica y declaración de IA](#91-limitaciones-encontradas-ética-algorítmica-y-declaración-de-ia)
   - [9.2 Conclusiones individuales y conclusión general](#92-conclusiones-individuales-y-conclusión-general)
10. [Sección 10 — Referencias](#sección-10--referencias)

---

## Sección 1 — Introducción y Contexto del Problema

La asignación óptima de recursos limitados es un problema fundamental en ingeniería de sistemas, logística de última milla y planificación presupuestal. Cuando una unidad de transporte dispone de una capacidad máxima $W$ y debe seleccionar qué paquetes discretos embarcar para maximizar el beneficio total sin exceder dicho límite, o cuando un servidor con memoria acotada decide qué cargas de trabajo alojar, las decisiones son binarias e indivisibles. Este escenario se formaliza como el **Problema de la Mochila 0/1 (*0/1 Knapsack Problem*)**, clasificado como $\text{NP-completo}$ en su versión de decisión y $\text{NP-difícil}$ en optimización.

A medida que crece el número de elementos candidatos ($n$), el espacio de subconjuntos posibles aumenta exponencialmente como $2^n$, haciendo computacionalmente inviables los enfoques ingenuos de búsqueda exhaustiva incluso para instancias moderadas ($n \ge 25$). Por ello resulta indispensable evaluar experimental y teóricamente los compromisos (*trade-offs*) entre tiempo de ejecución, consumo de memoria, garantía de optimalidad y huella energética.

El presente sistema comparativo desarrollado en **Python 3.15.2** contrasta cuatro implementaciones exactas bajo un contrato único de interfaz: **Fuerza Bruta** (estrategia base exhaustiva), **Backtracking con doble poda** (*Branch & Bound*, Unidad 2), **Programación Dinámica tabular 2D** (Unidad 3) y **Programación Dinámica optimizada mediante reducción de filas inviables y capacidad efectiva**. Asimismo, integra una evaluación experimental automatizada con semillas fijas, optimización cuantificada antes/después, medición doble de sostenibilidad (*Green Algorithms* + `CodeCarbon`) y un **Agente Basado en Reglas** 100 % determinista sustentado exclusivamente en métricas reales medidas.

---

## Sección 2 — Modelado Formal de la Problemática (Opción B)

### 2.1 Definición de entradas, salidas y restricciones

Sea una instancia del problema de la Mochila 0/1 representada por la tupla $\mathcal{I} = (n, w, v, W)$:

* **Entradas:**
  * $n \in \mathbb{Z}_{\ge 0}$: cantidad total de objetos disponibles.
  * $I = \{0, 1, \dots, n - 1\}$: conjunto finito de índices base $0$ ($I = \emptyset$ si $n = 0$).
  * $w = (w_0, w_1, \dots, w_{n-1})$: vector de pesos enteros. En el **dominio estándar de instancias reales**, los pesos son estrictamente positivos ($w_i \in \mathbb{Z}_{>0}$, es decir, $w_i \ge 1$).
  * $v = (v_0, v_1, \dots, v_{n-1}) \in \mathbb{Z}_{\ge 0}^n$: vector de beneficios enteros no negativos.
  * $W \in \mathbb{Z}_{\ge 0}$: capacidad máxima entera no negativa de la mochila (parámetro `capacidad`).
* **Variables de decisión:**
  $$x = (x_0, x_1, \dots, x_{n-1}) \in \{0, 1\}^n, \qquad x_i = \begin{cases} 1 & \text{si el objeto } i \text{ se incluye en la mochila,} \\ 0 & \text{si el objeto } i \text{ se excluye.} \end{cases}$$
* **Salidas (Contrato compartido en `algoritmos/`):**
  Toda estrategia devuelve un diccionario con tres claves obligatorias:
  * `beneficio_maximo` (`int`, $Z^* \in \mathbb{Z}_{\ge 0}$): beneficio máximo obtenido.
  * `peso_total` (`int`, $P^* \in \mathbb{Z}_{\ge 0}$): suma de los pesos de los objetos elegidos.
  * `objetos_seleccionados` (`list[int]`, $S^* \subseteq I$): lista ordenada ascendentemente de índices base $0$ con $x_i^* = 1$.
* **Restricciones y casos de borde:**
  1. **Capacidad:** $\sum_{i=0}^{n-1} w_i x_i \le W$.
  2. **Integralidad binaria:** $x_i \in \{0, 1\}$ para todo $i \in I$ (sin fraccionamiento ni multiplicidades).
  3. **Validación estricta de tipos y dominio:** Se rechazan booleanos (`type(x) is not int`), flotantes, cadenas, listas de distinta longitud y valores/capacidades negativos lanzando `TypeError` o `ValueError`. Como caso de borde documentado en el contrato, `fuerza_bruta` y `backtracking` admiten $w_i = 0$ (rechazando $w_i < 0$), mientras que `programacion_dinamica`, `programacion_dinamica_optimizada` y `agente_reglas` exigen estrictamente $w_i \ge 1$ conforme al dominio estándar.
  4. **Casos límite:** Cuando $n = 0$, $W = 0$ o todos los objetos exceden la capacidad ($\forall i \in I,\, w_i > W$), la salida canónica es `{"beneficio_maximo": 0, "peso_total": 0, "objetos_seleccionados": []}`.

### 2.2 Función objetivo

Sea $\mathcal{F} \subseteq \{0, 1\}^n$ el conjunto de asignaciones factibles:
$$\max_{x \in \mathcal{F}} Z(x) = \sum_{i=0}^{n-1} v_i x_i, \qquad \mathcal{F} = \left\{ x \in \{0, 1\}^n \;\middle|\; \sum_{i=0}^{n-1} w_i x_i \le W \right\}$$

Cuando existen empates en beneficio máximo ($Z^* > 0$), `fuerza_bruta` y `backtracking` desempatan determinísticamente conservando el subconjunto de **menor peso total**; las dos variantes de Programación Dinámica conservan la exclusión del último ítem procesado si incluir no supera estrictamente a excluir, garantizando en todas las estrategias idéntico beneficio óptimo $Z^*$ y factibilidad exacta.

**Caso canónico de verificación (Guía oficial):** Con $w = [2, 3, 4, 5]$, $v = [30, 40, 50, 60]$ y $W = 5$, las cuatro implementaciones coinciden exactamente en `beneficio_maximo = 70`, `peso_total = 5` y `objetos_seleccionados = [0, 1]`.

### 2.3 Estructuras de datos seleccionadas

| Componente | Estructura Elegida | Alternativas Descartadas | Justificación Técnica (Tiempo y Espacio) |
| :--- | :--- | :--- | :--- |
| **Vectores de entrada (`pesos`, `valores`)** | Listas paralelas unidimensionales (`list[int]`) | Lista de objetos `Item(peso, valor)` o diccionarios por ítem | Acceso indexado en $O(1)$ contiguo con espacio $\Theta(n)$, sin sobrecarga por objeto y respetando la firma compartida. |
| **Generación exhaustiva (Fuerza Bruta)** | Iterador perezoso `itertools.combinations(range(n), r)` | Materializar el conjunto potencia en `list[tuple]` | Evita consumir $\Theta(n \cdot 2^n)$ de RAM generando combinaciones en C bajo demanda con espacio auxiliar $\Theta(n)$. |
| **Ramas y cotas (Backtracking)** | Lista ordenada `orden` + pila dinámica `seleccion_actual` (`list[int]`) | Copiar listas completas en cada llamada recursiva | `orden` permite evaluar la cota fraccionaria sin mutar entradas; `append`/`pop` opera en $O(1)$ amortizado manteniendo espacio auxiliar $O(n)$. |
| **Tabla DP 2D (Original y Reducida)** | Matriz `list[list[int]]` de tamaño $(n+1)\times(W+1)$ o $(m+1)\times(C+1)$ | Arreglo 1D $O(W)$ o diccionario disperso *top-down* | Un arreglo 1D $O(W)$ calcula el beneficio óptimo pero no permite reconstruir directamente `objetos_seleccionados` sin estructuras auxiliares o Hirschberg. La matriz 2D reconstruye índices exactos en $O(n)$ (o $O(m)$) usando copias rápidas `anterior.copy()`. |
| **Interfaz y evidencia (Agente)** | `dict` tipado + `csv.DictReader` + huella `SHA-256` | Base de datos externa o heurística sin persistencia | El diccionario garantiza acceso $O(1)$ por clave y SHA-256 impide mezclar métricas de instancias distintas que coincidan en $(n, W)$. |

---

## Sección 3 — Estrategias Algorítmicas y Análisis Teórico

### 3.1 Estrategia Base: Fuerza Bruta (Exploración Exhaustiva)

Valida entradas, resuelve en $O(1)$ si $n=0$ o $W=0$ y recorre todas las combinaciones de tamaño $r = 1 \dots n$ mediante `itertools.combinations`, verificando la factibilidad ($\sum w_i \le W$) y actualizando el óptimo con desempate por menor peso.

```text
ALGORITMO FuerzaBrutaMochila(pesos, valores, capacidad)
1.  ValidarEntradas(pesos, valores, capacidad); n <- Longitud(pesos)
2.  SI n == 0 O capacidad == 0 ENTONCES RETORNAR {0, 0, []}
3.  mejor_beneficio <- 0; mejor_peso <- 0; mejores_objetos <- []
4.  PARA r <- 1 HASTA n HACER
5.      PARA CADA combinacion C EN Combinaciones({0..n-1}, r) HACER
6.          peso_actual <- Suma(pesos[i] para i en C)
7.          SI peso_actual <= capacidad ENTONCES
8.              beneficio_actual <- Suma(valores[i] para i en C)
9.              SI beneficio_actual > mejor_beneficio O
                   (beneficio_actual == mejor_beneficio Y mejor_beneficio > 0 Y peso_actual < mejor_peso) ENTONCES
10.                 mejor_beneficio <- beneficio_actual; mejor_peso <- peso_actual
11.                 mejores_objetos <- CopiaLista(C)
12. RETORNAR { mejor_beneficio, mejor_peso, OrdenarAscendente(mejores_objetos) }
```

* **Análisis Temporal (recurrencia y sumatorias):**
  * Modelo recursivo binario con costo constante por nodo:
    $$T_{\text{rec}}(n) = 2\,T_{\text{rec}}(n - 1) + c, \quad T_{\text{rec}}(0) = d \implies T_{\text{rec}}(n) = 2^n d + c \sum_{j=0}^{n-1} 2^j = \Theta(2^n)$$
  * En la implementación real sobre `itertools.combinations`, cada subconjunto de cardinalidad $r$ suma $r$ pesos y valores:
    $$T_{\text{impl}}(n) = \Theta(n) + \sum_{r=1}^{n} \binom{n}{r}(c_1 r + c_2) = \Theta(n) + c_1 \cdot n 2^{n-1} + c_2(2^n - 1) = \Theta(n \cdot 2^n)$$
  * **Casos:** Mejor caso degenerado ($n=0$ o $W=0$): $\Theta(n)$; mejor caso no trivial ($W \ge 1$): $\Omega(n \cdot 2^n)$ al no podar; caso promedio y peor caso: $\Theta(n \cdot 2^n)$.
* **Análisis Espacial:** $S_{\text{entrada}}(n) = \Theta(n)$; $S_{\text{aux}}(n) = \Theta(n)$ al evitar materializar los $2^n$ subconjuntos.

### 3.2 Estrategia Unidad 2: Backtracking con Doble Poda (*Branch & Bound*)

Filtra objetos factibles ($w_i \le W$) y los ordena por razón $v_i/w_i$ descendente (priorizando $w_i=0$ al inicio y menor peso ante empate) para hallar rápidamente una solución incumbente alta. Aplica: (1) **poda por factibilidad** y (2) **poda por cota superior fraccionaria entera** (`floor(cota + 1e-9) < mejor_beneficio`, usando comparación estricta para conservar el desempate por menor peso).

```text
ALGORITMO BacktrackingMochila(pesos, valores, capacidad)
1.  ValidarEntradas(pesos, valores, capacidad); SI n == 0 O capacidad == 0 ENTONCES RETORNAR {0, 0, []}
2.  orden <- Filtrar(i en {0..n-1} : pesos[i] <= capacidad) ordenados por v_i/w_i descendente
3.  m <- Longitud(orden); SI m == 0 ENTONCES RETORNAR {0, 0, []}
4.  mejor_beneficio <- 0; mejor_peso <- 0; mejores_objetos <- []; seleccion_actual <- []
5.  FUNCION CotaSuperior(pos, peso_actual, beneficio_actual):
6.      cota <- beneficio_actual; restante <- capacidad - peso_actual
7.      PARA k <- pos HASTA m - 1 HACER
8.          SI pesos[orden[k]] <= restante ENTONCES restante -= pesos[orden[k]]; cota += valores[orden[k]]
9.          SINO cota += valores[orden[k]] * (restante / pesos[orden[k]]); SALIR
10.     RETORNAR Piso(cota + 1e-9)
11. PROCEDIMIENTO Explorar(pos, peso_actual, beneficio_actual):
12.     ActualizarMejorSiSuperaOEmpataMenorPeso()
13.     SI pos == m O CotaSuperior(pos, peso_actual, beneficio_actual) < mejor_beneficio ENTONCES RETORNAR
14.     idx <- orden[pos]
15.     SI peso_actual + pesos[idx] <= capacidad ENTONCES
16.         Apilar(seleccion_actual, idx); Explorar(pos + 1, peso_actual + pesos[idx], beneficio_actual + valores[idx]); Desapilar(seleccion_actual)
17.     Explorar(pos + 1, peso_actual, beneficio_actual)
18. Explorar(0, 0, 0); RETORNAR { mejor_beneficio, mejor_peso, OrdenarAscendente(mejores_objetos) }
```

* **Análisis Temporal:** Preprocesamiento en $\Theta(n) + O(m \log m) = O(n \log n)$. Con $k = m - \text{pos}$ ítems restantes, `_cota_superior` cuesta $O(k)$ por nodo:
  $$T_{\text{árbol}}(k) = 2\,T_{\text{árbol}}(k-1) + c_1 k + c_2, \quad T_{\text{árbol}}(0) = c_0$$
  Usando la identidad $\sum_{j=0}^{m-1} 2^j(m-j) = 2^{m+1} - m - 2$, se obtiene:
  $$T_{\text{árbol}}(m) = (c_0 + 2c_1 + c_2)2^m - c_1 m - (2c_1 + c_2) = \Theta(2^m)$$
  * **Casos:** Peor caso (instancias altamente correlacionadas sin poda efectiva): $O(2^n)$; mejor caso degenerado ($m=0$): $\Theta(n)$; mejor caso no trivial (rama única podada en el primer nivel): $O(m^2)$ / $\Omega(n)$; caso promedio (instancias aleatorias no correlacionadas): factor de ramificación efectivo $b_{\text{ef}} \ll 2$.
* **Análisis Espacial:** $S_{\text{entrada}}(n) = \Theta(n)$; $S_{\text{aux}}(n) = \Theta(m) = O(n)$ (pila de recursión de profundidad máxima $m$, `orden` y `seleccion_actual`).

### 3.3 Estrategia Unidad 3: Programación Dinámica 2D y Matriz Reducida

Resuelve la recurrencia de Bellman para los primeros $i$ objetos y capacidad $c$:
$$D[i, c] = \begin{cases} 0 & \text{si } i = 0 \text{ o } c = 0 \\ D[i-1, c] & \text{si } w_i > c \\ \max\bigl(D[i-1, c],\; D[i-1, c - w_i] + v_i\bigr) & \text{si } w_i \le c \end{cases}$$

```text
ALGORITMO ResolverTabla(pesos, valores, capacidad, indices)
1.  SI indices esta vacio O capacidad == 0 ENTONCES RETORNAR {0, 0, []}
2.  D <- [ArregloDeCeros(capacidad + 1)]
3.  PARA CADA idx EN indices HACER
4.      anterior <- D[ultima]; actual <- Copia(anterior)
5.      PARA c <- pesos[idx] HASTA capacidad HACER
6.          incluir <- anterior[c - pesos[idx]] + valores[idx]
7.          SI incluir > actual[c] ENTONCES actual[c] <- incluir
8.      Agregar(D, actual)
9.  restante <- capacidad; seleccion <- []
10. PARA fila <- Longitud(indices) HASTA 1 PASO -1 HACER
11.     SI D[fila][restante] > D[fila - 1][restante] ENTONCES
12.         idx <- indices[fila - 1]; Agregar(seleccion, idx); restante -= pesos[idx]
13. RETORNAR { D[ultima][capacidad], capacidad - restante, Invertir(seleccion) }

ALGORITMO ProgramacionDinamicaOptimizada(pesos, valores, capacidad)
1.  ValidarEntrada(pesos, valores, capacidad)
2.  factibles <- [i para i en {0..n-1} si pesos[i] <= capacidad]
3.  capacidad_efectiva <- Minimo(capacidad, Suma(pesos[i] para i en factibles))
4.  RETORNAR ResolverTabla(pesos, valores, capacidad_efectiva, factibles)
```

* **Análisis Temporal y Espacial:**
  * **DP Original 2D:** Mejor caso ($n=0$ o $W=0$): $\Theta(n)$ tras validar. Caso promedio y peor caso ($n, W > 0$): $\Theta(n + (n+1)(W+1)) = \Theta(nW)$ (pseudopolinomial en $\log_2 W$ bits). Espacio de entrada $\Theta(n)$; espacio auxiliar $\Theta((n+1)(W+1)) = \Theta(nW)$.
  * **DP Optimizada (Matriz Reducida):** Sea $m \le n$ la cantidad de ítems factibles ($w_i \le W$) y $C = \min(W, \sum_{i \in \text{factibles}} w_i) \le W$. Mejor caso ($m=0$ o $C=0$): $\Theta(n)$; caso promedio y peor caso: $\Theta(n + (m+1)(C+1)) = O(nW)$ en tiempo y $\Theta((m+1)(C+1))$ en espacio auxiliar (entrada $\Theta(n)$).

### 3.4 Tabla comparativa de complejidad temporal y espacial

| Estrategia | Paradigma | Mejor Caso Temporal | Caso Promedio | Peor Caso Temporal | Espacio Entrada | Espacio Auxiliar | ¿Óptimo Global? |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Fuerza Bruta** | Búsqueda Exhaustiva | $\Theta(n)$ ($W=0$) / $\Omega(n\cdot 2^n)$ | $\Theta(n \cdot 2^n)$ | $\Theta(n \cdot 2^n)$ | $\Theta(n)$ | $\Theta(n)$ | Sí (hasta $n \approx 20$) |
| **Backtracking con Poda** | Branch & Bound (Unidad 2) | $\Theta(n)$ ($m=0$) / $O(m^2)$ | Subexponencial ($b_{\text{ef}} \ll 2$) | $O(2^n)$ | $\Theta(n)$ | $O(n)$ | Sí |
| **DP Tabular 2D** | Programación Dinámica (U3) | $\Theta(n)$ ($n=0$ o $W=0$) | $\Theta(n \cdot W)$ | $\Theta(n \cdot W)$ | $\Theta(n)$ | $\Theta(n \cdot W)$ | Sí ($w_i \ge 1$) |
| **DP Matriz Reducida** | DP Optimizada (Filas y $W$) | $\Theta(n)$ ($m=0$ o $C=0$) | $\Theta(n + m \cdot C)$ | $O(n \cdot W)$ | $\Theta(n)$ | $\Theta(m \cdot C)$ | Sí ($w_i \ge 1$) |

---

## Sección 4 — Implementación y Optimización

### 4.1 Estructura del proyecto y reproducibilidad

```text
Analisis_algoritmos/
├── algoritmos/           # fuerza_bruta.py, backtracking.py, programacion_dinamica.py, programacion_dinamica_optimizada.py
├── experimentacion/      # generador_datos.py, experimentos.py, graficas.py
├── optimizacion/         # comparar.py, graficar.py
├── sostenibilidad/       # sostenibilidad.py, estimacion_teorica.py
├── agente/               # agente_reglas.py, pruebas_agente.py
├── resultados/           # resultados.csv, optimizacion.csv, emisiones.csv, comparacion_dp.png, graficas/*.png
├── tests/                # test_fuerza_bruta.py, test_backtracking.py, test_programacion_dinamica.py
├── docs/                 # Reporte_Final_Mochila01.md/.pdf, reportes individuales y docs/referencias/
├── main.py               # Menú interactivo (12 opciones) y CLI unificada (--accion / --gui)
├── panel.py              # Aplicación gráfica de escritorio (Tkinter + Matplotlib)
├── Iniciar_panel.cmd     # Lanzador directo del panel en Windows
├── pytest.ini            # Descubrimiento unificado de las 55 pruebas en tests/ y agente/
└── requirements.txt      # pytest, psutil, py-cpuinfo, codecarbon, matplotlib, pandas, numpy
```

**Comandos exactos de instalación, pruebas y ejecución:**

```powershell
# 1. Crear entorno virtual e instalar dependencias
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Ejecutar las 55 pruebas unitarias, cruzadas y del agente
.\.venv\Scripts\pytest -v

# 3. Ejecutar comparación de estrategias, experimentos, sostenibilidad, optimización, agente y GUI
.\.venv\Scripts\python.exe main.py --accion comparar
.\.venv\Scripts\python.exe main.py --accion experimentos
.\.venv\Scripts\python.exe main.py --accion graficas_exp
.\.venv\Scripts\python.exe main.py --accion sostenibilidad
.\.venv\Scripts\python.exe main.py --accion teoria
.\.venv\Scripts\python.exe main.py --accion medir
.\.venv\Scripts\python.exe main.py --accion agente --umbrales --pesos "[5,500,10,600,15,700,20,800]" --valores "[10,20,30,40,50,60,70,80]" --capacidad 100
.\.venv\Scripts\python.exe main.py --gui
```

### 4.2 Código fuente de las estrategias principales

```python
# algoritmos/fuerza_bruta.py — Núcleo de búsqueda exhaustiva con iterador perezoso
def fuerza_bruta(pesos: list[int], valores: list[int], capacidad: int) -> dict:
    _validar_entradas(pesos, valores, capacidad)
    n = len(pesos)
    if n == 0 or capacidad == 0:
        return {"beneficio_maximo": 0, "peso_total": 0, "objetos_seleccionados": []}
    mejor_beneficio, mejor_peso, mejores_objetos = 0, 0, []
    for r in range(1, n + 1):
        for combo in itertools.combinations(range(n), r):
            peso_actual = sum(pesos[i] for i in combo)
            if peso_actual <= capacidad:
                beneficio_actual = sum(valores[i] for i in combo)
                if beneficio_actual > mejor_beneficio or (
                    beneficio_actual == mejor_beneficio and mejor_beneficio > 0 and peso_actual < mejor_peso
                ):
                    mejor_beneficio, mejor_peso, mejores_objetos = beneficio_actual, peso_actual, list(combo)
    return {"beneficio_maximo": mejor_beneficio, "peso_total": mejor_peso, "objetos_seleccionados": sorted(mejores_objetos)}
```

```python
# algoritmos/backtracking.py — Branch & Bound con ordenamiento v_i/w_i y doble poda
def backtracking(pesos: list[int], valores: list[int], capacidad: int) -> dict:
    _validar_entradas(pesos, valores, capacidad)
    n = len(pesos)
    if n == 0 or capacidad == 0:
        return {"beneficio_maximo": 0, "peso_total": 0, "objetos_seleccionados": []}
    orden = sorted(
        (i for i in range(n) if pesos[i] <= capacidad),
        key=lambda i: (pesos[i] > 0, -(valores[i] / pesos[i]) if pesos[i] > 0 else -valores[i], pesos[i]),
    )
    m = len(orden)
    if m == 0:
        return {"beneficio_maximo": 0, "peso_total": 0, "objetos_seleccionados": []}
    mejor_beneficio, mejor_peso, mejores_objetos, seleccion_actual = 0, 0, [], []

    def _cota_superior(pos: int, peso_actual: int, beneficio_actual: int) -> int:
        cota, peso_restante = float(beneficio_actual), capacidad - peso_actual
        for k in range(pos, m):
            idx = orden[k]; w, v = pesos[idx], valores[idx]
            if w <= peso_restante:
                peso_restante -= w; cota += v
            else:
                if w > 0: cota += v * (peso_restante / w)
                break
        return math.floor(cota + 1e-9)

    def _explorar(pos: int, peso_actual: int, beneficio_actual: int) -> None:
        nonlocal mejor_beneficio, mejor_peso, mejores_objetos
        if beneficio_actual > mejor_beneficio or (
            beneficio_actual == mejor_beneficio and mejor_beneficio > 0 and peso_actual < mejor_peso
        ):
            mejor_beneficio, mejor_peso, mejores_objetos = beneficio_actual, peso_actual, seleccion_actual.copy()
        if pos == m or _cota_superior(pos, peso_actual, beneficio_actual) < mejor_beneficio:
            return
        idx = orden[pos]; w, v = pesos[idx], valores[idx]
        if peso_actual + w <= capacidad:
            seleccion_actual.append(idx)
            _explorar(pos + 1, peso_actual + w, beneficio_actual + v)
            seleccion_actual.pop()
        _explorar(pos + 1, peso_actual, beneficio_actual)

    _explorar(0, 0, 0)
    return {"beneficio_maximo": mejor_beneficio, "peso_total": mejor_peso, "objetos_seleccionados": sorted(mejores_objetos)}
```

```python
# algoritmos/programacion_dinamica.py y programacion_dinamica_optimizada.py
def resolver_tabla(pesos: list[int], valores: list[int], capacidad: int, indices: list[int] | range) -> dict:
    if not indices or capacidad == 0:
        return {"beneficio_maximo": 0, "peso_total": 0, "objetos_seleccionados": []}
    tabla = [[0] * (capacidad + 1)]
    for indice in indices:
        peso, valor = pesos[indice], valores[indice]
        anterior = tabla[-1]; actual = anterior.copy()
        for disponible in range(peso, capacidad + 1):
            incluir = anterior[disponible - peso] + valor
            if incluir > actual[disponible]: actual[disponible] = incluir
        tabla.append(actual)
    restante, seleccion = capacidad, []
    for fila in range(len(indices), 0, -1):
        if tabla[fila][restante] > tabla[fila - 1][restante]:
            indice = indices[fila - 1]; seleccion.append(indice); restante -= pesos[indice]
    seleccion.reverse()
    return {"beneficio_maximo": tabla[-1][capacidad], "peso_total": capacidad - restante, "objetos_seleccionados": seleccion}

def programacion_dinamica_optimizada(pesos: list[int], valores: list[int], capacidad: int) -> dict:
    validar_entrada(pesos, valores, capacidad)
    factibles = [i for i, peso in enumerate(pesos) if peso <= capacidad]
    capacidad_efectiva = min(capacidad, sum(pesos[i] for i in factibles))
    return resolver_tabla(pesos, valores, capacidad_efectiva, factibles)
```

### 4.3 Optimización aplicada (Comparativa Antes vs. Después)

* **Problema detectado en v1 (`programacion_dinamica.py`):** Construye invariablemente $(n+1)\times(W+1)$ celdas incluso cuando gran parte de los paquetes superan individualmente la capacidad ($w_i > W$) o cuando la capacidad declarada $W$ excede la suma máxima de los paquetes factibles.
* **Optimización aplicada en v2 (`programacion_dinamica_optimizada.py`):** Conserva la tabla 2D para reconstruir exactamente los índices originales en $O(m)$, pero filtra `factibles` ($m \le n$ filas) y acota la capacidad efectiva $C = \min(W, \sum_{i \in \text{factibles}} w_i)$, conservando **100 % la corrección** verificada por `tests/test_programacion_dinamica.py` y `tests/test_backtracking.py`.
* **Medición real (`resultados/optimizacion.csv`):** Ejecutada en Windows 11 Pro for Workstations (compilación 26200), CPython 3.11.15, AMD Ryzen 9 9955HX y 47.2 GiB RAM mediante `optimizacion/comparar.py` (9 rondas alternadas con `perf_counter_ns` y 3 picos separados con `tracemalloc`):

| Caso ($n$) | $W$ | Óptimo | DP Original (ms) | DP Reducida (ms) | Mejora Tiempo (%) | DP Original (KiB) | DP Reducida (KiB) | Mejora Memoria (%) |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| `normal` (4) | 5 | 70 | 0.00152 | 0.00200 | -31.21 % | 1.10 | 1.27 | -14.89 % |
| `limite` (4) | 0 | 0 | 0.00040 | 0.00075 | -85.66 % | 0.45 | 0.75 | -68.42 % |
| `holgada_8` (8) | 72 | 105 | 0.01440 | 0.00621 | **+56.84 %** | 6.31 | 2.57 | **+59.28 %** |
| `holgada_16` (16) | 141 | 257 | 0.05084 | 0.01889 | **+62.85 %** | 23.57 | 6.62 | **+71.89 %** |
| `holgada_32` (32) | 270 | 517 | 0.18495 | 0.06505 | **+64.83 %** | 166.23 | 40.80 | **+75.45 %** |
| `holgada_64` (64) | 576 | 1009 | 0.86600 | 0.26000 | **+69.98 %** | 895.75 | 232.04 | **+74.10 %** |
| `holgada_128` (128) | 1149 | 2029 | 4.00850 | 1.16530 | **+70.93 %** | 3981.01 | 1077.25 | **+72.94 %** |
| `ajustada_32` (32) | 60 | 180 | 0.05049 | 0.05180 | -2.59 % | 18.47 | 18.85 | -2.07 % |

En `holgada_128`, el ahorro alcanza **+70.93 % en tiempo** y **+72.94 % en memoria** (con pico de **+75.45 %** en `holgada_32`); en contraste, cuando ningún objeto puede filtrarse (`ajustada_32`), el costo del pre-filtrado introduce una ligera sobrecarga de $-2.59\text{ \%}$, hallazgo que fundamenta directamente la regla R5 del agente.

---

## Sección 5 — Módulo de Agente Basado en Reglas (Obligatorio)

### 5.1 Arquitectura y base de reglas explícitas

El componente `agente/agente_reglas.py` opera **100 % de forma determinista y sin conexión** (sin LLM ni internet). Primero ejecuta `validar_entrada` antes de abrir cualquier CSV; luego verifica coincidencia exacta por huella `SHA-256` en `resultados/optimizacion.csv` (`R0`) y, en modo `--umbrales` (`recomendar_sistema`), aplica reglas explícitas `if/elif/else` calibradas con las métricas reales leídas de `resultados/optimizacion.csv`, `resultados/resultados.csv` y `resultados/emisiones.csv`:

| Regla | Condición Explícita (`if/elif/else`) | Estrategia Recomendada | Fundamento en Métricas Reales |
| :---: | :--- | :--- | :--- |
| **R0 (Exacta)** | `instancia_id` (SHA-256) en `optimizacion.csv`, `estado=="completada"` y dentro de `max_ms`/`max_kib` | Menor `tiempo_ms` o `memoria_kib` | Comparación certificada en la misma serie y óptimo. |
| **R1 (Límite)** | `capacidad == 0` o `n == 0` (sin huella exacta) | `programacion_dinamica` | En `optimizacion.csv` (`limite`), tarda `0.00040176 ms` y `0.4453 KiB`. |
| **R2 ($W$ alto)** | `capacidad_efectiva > max_w_dp` (`1149`) | `fuerza_bruta` ($n \le 12$) o `backtracking` ($n > 12$) | Evita tablas $O(nW)$ gigantes con espacio $O(n)$ sustentado en `emisiones.csv` / `resultados.csv`. |
| **R3 (Holgada)** | `(m < n or C < W)` y `(n >= 8 or reduccion_celdas >= 20%)` | `programacion_dinamica_optimizada` | Ahorro medido de `56.84 %`–`70.93 %` en tiempo y `59.28 %`–`75.45 %` en memoria. |
| **R4 (Multi-CSV)** | `(n >= 15 or (prioridad == "memoria" and n >= 10))` y `bt_ref < dp_ref` en `resultados.csv` | `backtracking` | Para $n=15$–$100$, Backtracking mide `0.037`–`0.3535 ms` y `3.73`–`15.34 KiB` vs. DP (`0.0538`–`3.5753 ms`, `15.73`–`1754.29 KiB`). |
| **R5 (Ajustada)** | Carga pequeña ($n < 15$) sin reducción de matriz | `programacion_dinamica` | Evita la sobrecarga de filtrado medida en `ajustada_32` (`-2.59 %`). |

```python
# Fragmento real de agente/agente_reglas.py — Regla R4 (comparación con resultados.csv)
    if bt_res and dp_res and (n >= 15 or (prioridad == "memoria" and n >= 10)):
        bt_ref = _fila_mas_cercana(bt_res, "tamano_n", n)
        dp_ref = _fila_mas_cercana(dp_res, "tamano_n", n)
        t_bt, m_bt = float(bt_ref["tiempo_mediana_ms"]), float(bt_ref["memoria_pico_kib"])
        t_dp, m_dp = float(dp_ref["tiempo_mediana_ms"]), float(dp_ref["memoria_pico_kib"])
        if ((prioridad == "tiempo" and t_bt < t_dp) or (prioridad == "memoria" and m_bt < m_dp)) and t_bt <= limite_t and m_bt <= limite_m:
            return {
                "estrategia": "backtracking",
                "explicacion": f"{contexto}. Regla basada en resultados.csv (prioridad {prioridad}): para n={bt_ref['tamano_n']} comparable, backtracking midió {t_bt:.4g} ms y {m_bt:.4g} KiB frente a {t_dp:.4g} ms y {m_dp:.4g} KiB de programacion_dinamica (mientras fuerza_bruta es inviable desde n=25 por timeout).{nota_fb}",
            }
```

### 5.2 Pruebas de validación (Normal, Límite e Inválida)

Salidas reales capturadas en vivo desde `main.py` (y cubiertas por las 9 pruebas de `agente/pruebas_agente.py`):

```text
--- ESCENARIO 1: Caso Normal (n=4, W=5, evidencia exacta) ---
> python main.py --accion agente --prioridad tiempo
EXIT 0: n=4, W=5. Se recomienda programacion_dinamica por menor tiempo entre 2 opciones viables de 2 medidas. Tiempo mediano 0.00152266 ms, pico mediano 1.10156 KiB y beneficio 70 igual al óptimo verificado.

--- ESCENARIO 2A: Caso Límite (W=0) ---
> python main.py --accion agente --capacidad 0
EXIT 0: n=4, W=0. Se recomienda programacion_dinamica por menor tiempo entre 2 opciones viables de 2 medidas. Tiempo mediano 0.000401758 ms, pico mediano 0.445312 KiB y beneficio 0 igual al óptimo verificado.

--- ESCENARIO 2B: Caso Límite W > max_w_dp (n=20, pesos=[300..490], W=3000) ---
> python main.py --accion agente --umbrales --pesos "[300,310,...,490]" --valores "[50,55,...,145]" --capacidad 3000
EXIT 0: n=20, W=3000. Regla de capacidad elevada (W efectiva=3000 > 1149): backtracking evita construir matrices O(nW) manteniendo espacio O(n). Referencia en resultados.csv (n=20): 0.0409 ms y 4.32 KiB.

--- ESCENARIO 3: Entrada Inválida (W=-1) ---
> python main.py --accion agente --capacidad -1
EXIT 1 (stderr): Operación rechazada. La capacidad debe ser no negativa.
```

---

## Sección 6 — Evaluación Experimental y Escalabilidad

### 6.1 Diseño del experimento y entorno de pruebas

* **Hardware verificado (`resultados/resultados.csv`):** AMD Ryzen 5 220 w/ Radeon 740M Graphics (6 núcleos físicos / 12 lógicos), 15.18 GB RAM, Windows 11 (Build 10.0.26300), Python 3.15.2.
* **Instancias reproducibles (`experimentacion/generador_datos.py`):** 7 tamaños crecientes $n \in \{5, 10, 15, 20, 25, 50, 100\}$ con `seed = 42 + n`, $w_i \in [1, 30]$, $v_i \in [10, 100]$ y $W = \max(1, \lfloor 0.5 \sum w_i \rfloor)$.
* **Instrumentación separada (`experimentacion/experimentos.py`):** Tiempo medido con `time.perf_counter_ns()` (7 repeticiones, 1 para Fuerza Bruta en $n \ge 20$) en bloque separado de memoria pico medida con `tracemalloc` tras `gc.collect()` (3 rondas), ejecutando en subprocesos aislados (`spawn`) con límite duro **`TIMEOUT = 10.0 s`**.

### 6.2 Resultados de tiempo de ejecución, memoria y calidad de solución

| $n$ | $W$ | Óptimo Ref. | Estrategia | Estado | Repet. | Tiempo Mediana (ms) | Tiempo Promedio (ms) | Memoria Pico (KiB) | Optimalidad |
| :-: | :-: | :-: | :--- | :--- | :-: | :-: | :-: | :-: | :-: |
| **5** | 31 | 195 | `fuerza_bruta` | `completada` | 7 | 0.0153 | 0.015786 | 1.7891 | 100.0 % |
| **5** | 31 | 195 | `backtracking` | `completada` | 7 | 0.0084 | 0.010614 | 2.6328 | 100.0 % |
| **5** | 31 | 195 | `programacion_dinamica` | `completada` | 7 | 0.0085 | 0.008786 | 2.6484 | 100.0 % |
| **10** | 76 | 346 | `fuerza_bruta` | `completada` | 7 | 0.5138 | 0.512600 | 4.2500 | 100.0 % |
| **10** | 76 | 346 | `backtracking` | `completada` | 7 | 0.0150 | 0.016357 | 3.2031 | 100.0 % |
| **10** | 76 | 346 | `programacion_dinamica` | `completada` | 7 | 0.0244 | 0.025186 | 8.1328 | 100.0 % |
| **15** | 110 | 656 | `fuerza_bruta` | `completada` | 7 | 18.0158 | 19.022029 | 8.5938 | 100.0 % |
| **15** | 110 | 656 | `backtracking` | `completada` | 7 | 0.0370 | 0.038143 | 3.7266 | 100.0 % |
| **15** | 110 | 656 | `programacion_dinamica` | `completada` | 7 | 0.0538 | 0.055029 | 15.7266 | 100.0 % |
| **20** | 141 | 924 | `fuerza_bruta` | `completada` | 1 | 694.6776 | 694.677600 | 10.5859 | 100.0 % |
| **20** | 141 | 924 | `backtracking` | `completada` | 7 | 0.0409 | 0.047529 | 4.3203 | 100.0 % |
| **20** | 141 | 924 | `programacion_dinamica` | `completada` | 7 | 0.0886 | 0.090957 | 25.4844 | 100.0 % |
| **25** | 161 | 1187 | `fuerza_bruta` | `timeout` (>10 s) | 0 | — | — | — | — |
| **25** | 161 | 1187 | `backtracking` | `completada` | 7 | 0.0720 | 0.078914 | 5.1016 | 100.0 % |
| **25** | 161 | 1187 | `programacion_dinamica` | `completada` | 7 | 0.1305 | 0.133100 | 39.1797 | 100.0 % |
| **50** | 439 | 2053 | `fuerza_bruta` | `omitida_timeout` | 0 | — | — | — | — |
| **50** | 439 | 2053 | `backtracking` | `completada` | 7 | 0.1363 | 0.146300 | 8.2422 | 100.0 % |
| **50** | 439 | 2053 | `programacion_dinamica` | `completada` | 7 | 0.7695 | 0.888757 | 334.5781 | 100.0 % |
| **100** | 752 | 4486 | `fuerza_bruta` | `omitida_timeout` | 0 | — | — | — | — |
| **100** | 752 | 4486 | `backtracking` | `completada` | 7 | 0.3535 | 0.352929 | 15.3359 | 100.0 % |
| **100** | 752 | 4486 | `programacion_dinamica` | `completada` | 7 | 3.5753 | 3.646957 | 1754.2891 | 100.0 % |

### 6.3 Gráficas de escalabilidad y contraste crítico teoría–experimento

![Tiempo de ejecución vs Tamaño de entrada](../resultados/graficas/tiempo_vs_n.png)
*Figura 6.1 — Tiempo mediano de ejecución (ms, escala log) vs. tamaño de entrada $n$, mostrando el quiebre exponencial de Fuerza Bruta hasta su timeout en $n=25$.*

![Pico de memoria Python vs Tamaño de entrada](../resultados/graficas/memoria_vs_n.png)
*Figura 6.2 — Pico de memoria Python con `tracemalloc` (KiB, escala log) vs. $n$: escalamiento lineal reducido en Backtracking ($15.34\text{ KiB}$) frente al crecimiento $\Theta(nW)$ de DP ($1754.29\text{ KiB}$).*

![Escalabilidad comparativa Mochila 0/1](../resultados/graficas/comparativa_escalabilidad.png)
*Figura 6.3 — Panel comparativo integrado de tiempo y memoria para Fuerza Bruta, Backtracking y Programación Dinámica.*

![Comparación DP original vs matriz reducida](../resultados/comparacion_dp.png)
*Figura 6.4 — Comparación antes/después entre DP original y DP optimizada en la familia holgada ($n \in \{8, 16, 32, 64, 128\}$).*

**Contraste crítico teoría–experimento:**
1. **Explosión $\Theta(n \cdot 2^n)$:** En incrementos de $+5$ elementos ($n=5 \to 10 \to 15 \to 20$), Fuerza Bruta multiplica su tiempo mediano por $33.6\times$, $35.1\times$ y $38.6\times$ (cercano al factor teórico $2^5 = 32\times$ multiplicado por la razón lineal de $n$), volviéndose intratable en $n=25$.
2. **Eficacia de la poda:** Aunque Backtracking comparte cota peor-caso $O(2^n)$, en distribuciones uniformes logra **$16{,}984.8\times$ de aceleración** sobre Fuerza Bruta en $n=20$ ($0.0409\text{ ms}$ vs. $694.68\text{ ms}$) y supera a DP en **$10.11\times$ en tiempo** y **$114.39\times$ en memoria** para $n=100$ debido a que $W = \lfloor 0.5\sum w_i \rfloor$ crece linealmente con $n$, tornando $\Theta(nW)$ cuadrático en $n$.
3. **Constantes ocultas de Python y localidad de caché:** Entre $n=50$ ($W=439$) y $n=100$ ($W=752$), las celdas teóricas de DP crecen $3.39\times$, pero la memoria medida aumenta $5.24\times$ ($334.58 \to 1754.29\text{ KiB}$) y el tiempo $4.65\times$ al rebasar la localidad de caché L1/L2/L3 y asignar cientos de miles de referencias a objetos `int`.

---

## Sección 7 — Sostenibilidad Computacional (Green Algorithms)

### 7.1 Medición real de emisiones con `CodeCarbon`

Ejecutado mediante `sostenibilidad/sostenibilidad.py` usando `OfflineEmissionsTracker` (`CodeCarbon v3.3.3`, región `MEX = 0.47402 kg CO2eq/kWh`) con lotes calibrados ($\sim 0.28\text{–}1.76\text{ s}$) sobre el equipo **AMD Ryzen 5 220 w/ Radeon 740M Graphics (6C/12T), 15.18 GB RAM, Windows 11 Build 10.0.26300, Python 3.15.2**:

| $n$ | $W$ | Estrategia | Estado | Repet. | Duración Lote (s) | Duración / ejec. (s) | Energía / ejec. (kWh) | Emisiones Lote (kg $\text{CO}_2$) | Emisiones / ejec. ($\text{g CO}_2\text{eq}$) |
| :-: | :-: | :--- | :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| **5** | 31 | `fuerza_bruta` | `completada` | 38,216 | 0.639466 | $1.6733 \times 10^{-5}$ | $9.9626 \times 10^{-11}$ | $1.8047 \times 10^{-6}$ | $4.7225 \times 10^{-8}$ |
| **5** | 31 | `backtracking` | `completada` | 29,850 | 0.392083 | $1.3135 \times 10^{-5}$ | $5.9623 \times 10^{-11}$ | $8.4364 \times 10^{-7}$ | $2.8263 \times 10^{-8}$ |
| **5** | 31 | `programacion_dinamica` | `completada` | 38,338 | 0.427049 | $1.1139 \times 10^{-5}$ | $5.9080 \times 10^{-11}$ | $1.0737 \times 10^{-6}$ | $2.8005 \times 10^{-8}$ |
| **5** | 31 | `programacion_dinamica_optimizada` | `completada` | 26,845 | 0.281664 | $1.0492 \times 10^{-5}$ | $4.8895 \times 10^{-11}$ | $6.2219 \times 10^{-7}$ | $2.3177 \times 10^{-8}$ |
| **10** | 76 | `fuerza_bruta` | `completada` | 946 | 0.922197 | $9.7484 \times 10^{-4}$ | $4.5769 \times 10^{-9}$ | $2.0524 \times 10^{-6}$ | $2.1695 \times 10^{-6}$ |
| **10** | 76 | `backtracking` | `completada` | 31,746 | 0.727152 | $2.2905 \times 10^{-5}$ | $1.0858 \times 10^{-10}$ | $1.6340 \times 10^{-6}$ | $5.1470 \times 10^{-8}$ |
| **10** | 76 | `programacion_dinamica` | `completada` | 18,489 | 0.806107 | $4.3599 \times 10^{-5}$ | $2.1390 \times 10^{-10}$ | $1.8747 \times 10^{-6}$ | $1.0139 \times 10^{-7}$ |
| **10** | 76 | `programacion_dinamica_optimizada` | `completada` | 13,001 | 0.564302 | $4.3404 \times 10^{-5}$ | $2.1434 \times 10^{-10}$ | $1.3209 \times 10^{-6}$ | $1.0160 \times 10^{-7}$ |
| **15** | 110 | `fuerza_bruta` | `completada` | 33 | 1.055567 | $3.1987 \times 10^{-2}$ | $1.4667 \times 10^{-7}$ | $2.2943 \times 10^{-6}$ | $6.9525 \times 10^{-5}$ |
| **15** | 110 | `backtracking` | `completada` | 17,467 | 1.032613 | $5.9118 \times 10^{-5}$ | $3.2457 \times 10^{-10}$ | $2.6873 \times 10^{-6}$ | $1.5385 \times 10^{-7}$ |
| **15** | 110 | `programacion_dinamica` | `completada` | 9,389 | 0.512607 | $5.4596 \times 10^{-5}$ | $3.0117 \times 10^{-10}$ | $1.3404 \times 10^{-6}$ | $1.4276 \times 10^{-7}$ |
| **15** | 110 | `programacion_dinamica_optimizada` | `completada` | 17,094 | 1.594652 | $9.3287 \times 10^{-5}$ | $4.4934 \times 10^{-10}$ | $3.6409 \times 10^{-6}$ | $2.1299 \times 10^{-7}$ |
| **20** | 141 | `fuerza_bruta` | `completada` | 1 | 1.188359 | $1.188359$ | $5.6075 \times 10^{-6}$ | $2.6581 \times 10^{-6}$ | $2.6581 \times 10^{-3}$ |
| **20** | 141 | `backtracking` | `completada` | 14,405 | 1.031024 | $7.1574 \times 10^{-5}$ | $3.4545 \times 10^{-10}$ | $2.3588 \times 10^{-6}$ | $1.6375 \times 10^{-7}$ |
| **20** | 141 | `programacion_dinamica` | `completada` | 4,158 | 0.789154 | $1.8979 \times 10^{-4}$ | $9.8812 \times 10^{-10}$ | $1.9476 \times 10^{-6}$ | $4.6839 \times 10^{-7}$ |
| **20** | 141 | `programacion_dinamica_optimizada` | `completada` | 4,181 | 0.735019 | $1.7580 \times 10^{-4}$ | $8.7847 \times 10^{-10}$ | $1.7410 \times 10^{-6}$ | $4.1641 \times 10^{-7}$ |
| **25** | 161 | `fuerza_bruta` | `timeout` (>5 s) | 0 | — | — | — | — | — |
| **25** | 161 | `backtracking` | `completada` | 6,640 | 0.845921 | $1.2740 \times 10^{-4}$ | $5.9428 \times 10^{-10}$ | $1.8705 \times 10^{-6}$ | $2.8170 \times 10^{-7}$ |
| **25** | 161 | `programacion_dinamica` | `completada` | 7,434 | 1.759439 | $2.3668 \times 10^{-4}$ | $1.2058 \times 10^{-9}$ | $4.2491 \times 10^{-6}$ | $5.7158 \times 10^{-7}$ |
| **25** | 161 | `programacion_dinamica_optimizada` | `completada` | 5,449 | 1.332153 | $2.4448 \times 10^{-4}$ | $1.1702 \times 10^{-9}$ | $3.0227 \times 10^{-6}$ | $5.5472 \times 10^{-7}$ |
| **50** | 439 | `fuerza_bruta` | `omitida_timeout` | 0 | — | — | — | — | — |
| **50** | 439 | `backtracking` | `completada` | 5,395 | 0.995802 | $1.8458 \times 10^{-4}$ | $8.6392 \times 10^{-10}$ | $2.2093 \times 10^{-6}$ | $4.0951 \times 10^{-7}$ |
| **50** | 439 | `programacion_dinamica` | `completada` | 896 | 1.200312 | $1.3396 \times 10^{-3}$ | $6.0158 \times 10^{-9}$ | $2.5550 \times 10^{-6}$ | $2.8516 \times 10^{-6}$ |
| **50** | 439 | `programacion_dinamica_optimizada` | `completada` | 932 | 1.236085 | $1.3263 \times 10^{-3}$ | $5.9818 \times 10^{-9}$ | $2.6427 \times 10^{-6}$ | $2.8355 \times 10^{-6}$ |
| **100** | 752 | `fuerza_bruta` | `omitida_timeout` | 0 | — | — | — | — | — |
| **100** | 752 | `backtracking` | `completada` | 2,624 | 1.360302 | $5.1841 \times 10^{-4}$ | $3.0387 \times 10^{-9}$ | $3.7796 \times 10^{-6}$ | $1.4404 \times 10^{-6}$ |
| **100** | 752 | `programacion_dinamica` | `completada` | 286 | 1.056796 | $3.6951 \times 10^{-3}$ | $2.2832 \times 10^{-8}$ | $3.0954 \times 10^{-6}$ | $1.0823 \times 10^{-5}$ |
| **100** | 752 | `programacion_dinamica_optimizada` | `completada` | 291 | 1.674995 | $5.7560 \times 10^{-3}$ | $3.3813 \times 10^{-8}$ | $4.6642 \times 10^{-6}$ | $1.6028 \times 10^{-5}$ |

### 7.2 Estimación teórica simplificada (Proxy de operaciones)

El módulo `sostenibilidad/estimacion_teorica.py` calcula el proxy de operaciones elementales independiente del hardware ($W = 100$):

| $n$ | $2^n$ (FB Comb.) | $n \cdot 2^n$ (FB Ops) | $2^n$ (BT Peor Caso) | $n^2$ (Proxy BT Poda) | $n \cdot W$ (DP Ops) | Crecimiento FB (vs. $n=5$) |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **5** | 32 | 160 | 32 | 25 | 500 | $1.0\times$ |
| **10** | 1,024 | 10,240 | 1,024 | 100 | 1,000 | $32.0\times$ |
| **15** | 32,768 | 491,520 | 32,768 | 225 | 1,500 | $1{,}024.0\times$ |
| **20** | 1,048,576 | 20,971,520 | 1,048,576 | 400 | 2,000 | $32{,}768.0\times$ |

### 7.3 Reflexión crítica sobre eficiencia energética

Conforme a los principios de *Green Algorithms* (Lannelongue et al., 2021), la huella energética de un cálculo ($E = t \cdot (P_{\text{CPU}} + P_{\text{RAM}}) \cdot \text{PUE}$) escala directamente con la duración de cómputo y el tráfico de memoria. Sobre exactamente el mismo hardware en $n=20$, sustituir Fuerza Bruta por Backtracking o Programación Dinámica redujo energía y emisiones por ejecución en **$16{,}233\times$** y **$5{,}675\times$**, respectivamente. Incluso entre estrategias viables en $n=100, W=752$, Backtracking consumió **$7.51\times$ menos energía** que DP ($3.04 \times 10^{-9}$ vs. $2.28 \times 10^{-8}\text{ kWh}$). Asimismo, nótese que en `resultados/emisiones.csv` la DP optimizada presenta una ligera desventaja en $n=100$ donde los 100 ítems son factibles y $\sum w_i > W$, ya que el filtro de factibles no recorta celdas pero añade trabajo inicial — confirmando la coherencia entre la estimación teórica y la medición física de `CodeCarbon`.

---

## Sección 8 — Módulo de IA Generativa (Opcional / Crédito Extra)

**No aplica** — el equipo implementó únicamente el **Agente Basado en Reglas obligatorio de la Sección 5**, operando de forma 100 % determinista (`if/elif/else` y huella SHA-256 sobre los CSV medidos localmente), sin dependencia de modelos de lenguaje ni conexión a internet.

---

## Sección 9 — Limitaciones, Ética Algorítmica y Conclusiones

### 9.1 Limitaciones encontradas, ética algorítmica y declaración de IA

* **Limitaciones técnicas:**
  1. **Naturaleza pseudopolinomial de DP:** Tanto la DP original como la matriz reducida dependen linealmente de $W$ (o $C$); capacidades millonarias exigen escalamiento de pesos o uso de Backtracking.
  2. **Peor caso exponencial de Backtracking:** Ante instancias sintéticas con razón $v_i/w_i$ constante o empates masivos, la cota fraccionaria pierde poder de poda y el algoritmo tiende a $O(2^n)$.
  3. **Intratabilidad de Fuerza Bruta y estimación TDP:** Fuerza Bruta excede el timeout desde $n=25$, mientras que `CodeCarbon` en Windows sin acceso directo a RAPL por proceso estima la potencia CPU/RAM por lotes mediante modelos de TDP.
* **Consideraciones de ética algorítmica:**
  * **Equidad en asignación de recursos:** Maximizar exclusivamente $\sum v_i x_i$ puede discriminar sistemáticamente paquetes esenciales de bajo margen económico o entregas a zonas remotas de alto costo de peso; en despliegue real deben imponerse cuotas mínimas de equidad.
  * **Transparencia científica:** Todas las mediciones se reportan sin alteración, incluyendo los casos desfavorables (`ajustada_32` con $-2.59\text{ \%}$ y los timeouts desde $n=25$).
* **Declaración explícita de uso de herramientas externas e IA:** El proyecto utilizó Python 3.15.2, `pytest`, `psutil`, `py-cpuinfo`, `CodeCarbon (v3.3.3)`, `pandas`, `matplotlib`, `numpy`, `Tkinter` y `ReportLab`, además de asistencia de Inteligencia Artificial (*Antigravity*) como apoyo para verificación contra la rúbrica, integración modular de scripts y compilación documental. Todas las pruebas automatizadas (`55 passed`) y mediciones reales fueron ejecutadas y verificadas directamente por el equipo en entorno local.

### 9.2 Conclusiones individuales y conclusión general

* **Integrante 1 (Modelado, Fuerza Bruta y Sostenibilidad):** La formalización estricta del contrato de datos permitió integrar sin fricciones las implementaciones de los tres integrantes, mientras que la doble medición con `CodeCarbon` y proxy teórico comprobó que corregir la complejidad asintótica reduce el consumo energético en varios órdenes de magnitud sin cambiar de hardware.
* **Integrante 2 (Backtracking, Experimentación y Gráficas):** La implementación de la cota fraccionaria con desempate determinista y el protocolo aislado (`perf_counter_ns` separado de `tracemalloc` en subprocesos con semilla fija) mostraron empíricamente cómo la poda supera tanto a Fuerza Bruta ($16{,}984.8\times$ en $n=20$) como a DP en instancias aleatorias crecientes.
* **Integrante 3 (Programación Dinámica, Optimización, Agente e Integración):** La reducción de filas inviables y capacidad efectiva ahorró hasta $70.93\text{ \%}$ en tiempo y $75.45\text{ \%}$ en memoria en casos holgados manteniendo 100 % de exactitud, y el agente determinista con huella SHA-256 y reglas `if/elif/else` garantizó recomendaciones reproducibles y auditables desde CLI y GUI.
* **Conclusión general del equipo:** Ninguna estrategia domina universalmente todos los regímenes de $(n, W)$: Backtracking sobresale en instancias aleatorias de capacidad alta, DP reducida destaca en instancias holgadas con ítems inviables, y DP base evita sobrecarga de pre-filtrado en instancias pequeñas o ajustadas; articularlas bajo un agente basado en reglas maximiza tanto el desempeño como la eficiencia energética.

---

## Sección 10 — Referencias

1. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to Algorithms* (4th ed.). MIT Press.
2. Martello, S., & Toth, P. (1990). *Knapsack Problems: Algorithms and Computer Implementations*. John Wiley & Sons.
3. Kellerer, H., Pferschy, U., & Pisinger, D. (2004). *Knapsack Problems*. Springer.
4. Lannelongue, L., Grealey, J., & Inouye, M. (2021). Green Algorithms: Quantifying the Carbon Footprint of Computation. *Advanced Science*, 8(12), 2100707.
5. Courty, B., et al. (2024). *CodeCarbon: Track emissions from Compute*. https://github.com/mlco2/codecarbon
6. Python Software Foundation. (2025). *Python Standard Library (`itertools`, `time`, `tracemalloc`, `multiprocessing`, `unittest`)*. https://docs.python.org/3/library/
