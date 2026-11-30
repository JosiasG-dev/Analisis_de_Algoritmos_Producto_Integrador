"""Panel de escritorio del integrante 3 para resolver y evaluar la mochila 0/1."""
import json
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from agente.agente_reglas import CSV_INCLUIDO, recomendar
from algoritmos.programacion_dinamica import programacion_dinamica, validar_entrada
from algoritmos.programacion_dinamica_optimizada import programacion_dinamica_optimizada
from optimizacion.comparar import SALIDA_LOCAL, casos
from optimizacion.graficar import cargar_pares, dibujar_escalabilidad, exportar

TINTA = "#172c3d"
SECUNDARIO = "#476170"
FONDO = "#edf3f5"
BLANCO = "#ffffff"
VERDE = "#00685f"
MAX_CELDAS = 2_000_000

ETIQUETAS_CASOS = {
    "normal": "Ejemplo de cuatro paquetes",
    "limite": "Capacidad cero",
    "ajustada_32": "Capacidad ajustada · 32 paquetes",
}
NOMBRES_METODOS = {
    "programacion_dinamica": "Matriz original",
    "programacion_dinamica_optimizada": "Matriz reducida",
}
MODOS = ("Ambas versiones", *NOMBRES_METODOS.values())


def configurar_estilos(ventana):
    ventana.configure(background=FONDO)
    estilo = ttk.Style(ventana)
    estilo.theme_use("clam")
    estilo.configure(".", font=("Segoe UI", 10), foreground=TINTA, background=FONDO)
    estilo.configure("Card.TFrame", background=BLANCO)
    estilo.configure("Header.TFrame", background=TINTA)
    estilo.configure("Header.TLabel", background=TINTA, foreground=BLANCO,
                     font=("Segoe UI Semibold", 24))
    estilo.configure("HeaderDetail.TLabel", background=TINTA, foreground="#c3e0e4")
    estilo.configure("Card.TLabel", background=BLANCO)
    estilo.configure("Detail.TLabel", background=BLANCO, foreground=SECUNDARIO)
    estilo.configure("Title.TLabel", background=BLANCO, font=("Segoe UI Semibold", 15))
    estilo.configure("Accent.TButton", padding=(12, 7), foreground=BLANCO, background=VERDE)
    estilo.map("Accent.TButton", foreground=[("disabled", "#476170")],
               background=[("disabled", "#d9e3e7"), ("active", "#00544d")])
    estilo.configure("TButton", padding=(10, 6))
    estilo.configure("TNotebook", borderwidth=0, tabmargins=(0, 0, 0, 0))
    estilo.configure("TNotebook.Tab", padding=(17, 8), background="#dae6ea")
    estilo.map("TNotebook.Tab", background=[("selected", BLANCO)])
    estilo.configure("Treeview", rowheight=26, background=BLANCO, fieldbackground=BLANCO)
    estilo.configure("Treeview.Heading", background="#dfebee", padding=(4, 4))


def crear_tabla(padre, columnas, altura):
    contenedor = ttk.Frame(padre, style="Card.TFrame")
    tabla = ttk.Treeview(contenedor, columns=[col[0] for col in columnas],
                         show="headings", height=altura)
    barra = ttk.Scrollbar(contenedor, command=tabla.yview)
    tabla.configure(yscrollcommand=barra.set)
    barra.pack(side="right", fill="y")
    tabla.pack(side="left", fill="both", expand=True)
    for clave, titulo, ancho, alineacion in columnas:
        tabla.heading(clave, text=titulo)
        tabla.column(clave, width=ancho, minwidth=ancho // 2, anchor=alineacion)
    return contenedor, tabla


def numero(valor, precision=2):
    return f"{float(valor):.{precision}f}".replace(".", ",")


class PanelMochila:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Mochila 0/1 · Panel de optimización")
        self.ventana.geometry("1120x770")
        self.ventana.minsize(930, 700)
        configurar_estilos(ventana)
        self.archivo = CSV_INCLUIDO
        self.proceso_medicion = None
        self.casos = {ETIQUETAS_CASOS.get(nombre, f"Capacidad holgada · {len(pesos)} paquetes"):
                      (pesos, valores, capacidad) for nombre, pesos, valores, capacidad, _ in casos()}
        self.caso = tk.StringVar(value=ETIQUETAS_CASOS["normal"])
        self.modo = tk.StringVar(value=MODOS[0])
        self.pesos = tk.StringVar()
        self.valores = tk.StringVar()
        self.capacidad = tk.StringVar()
        self.prioridad = tk.StringVar(value="tiempo")
        self.max_ms = tk.StringVar()
        self.max_kib = tk.StringVar()
        self.resumen = tk.StringVar()
        self.recomendacion = tk.StringVar()
        self.estado = tk.StringVar(value="Serie incluida · resultados/optimizacion.csv")

        cabecera = ttk.Frame(ventana, style="Header.TFrame", padding=(24, 14))
        cabecera.pack(fill="x")
        ttk.Label(cabecera, text="Mochila 0/1", style="Header.TLabel").pack(anchor="w")
        ttk.Label(cabecera, text="Selección óptima de paquetes mediante programación dinámica",
                  style="HeaderDetail.TLabel").pack(anchor="w", pady=(4, 0))
        ttk.Label(ventana, textvariable=self.estado, foreground=SECUNDARIO, padding=(22, 8)).pack(
            side="bottom", fill="x")

        self.pestanas = ttk.Notebook(ventana)
        self.pestanas.pack(fill="both", expand=True, padx=20, pady=(14, 0))
        self.crear_resolucion()
        self.crear_mediciones()
        self.cargar_caso()
        self.cargar_serie(CSV_INCLUIDO)
        self.resolver()
        for variable in (self.pesos, self.valores, self.capacidad, self.modo):
            variable.trace_add("write", self.invalidar_instancia)
        for variable in (self.prioridad, self.max_ms, self.max_kib):
            variable.trace_add("write", self.invalidar_recomendacion)

    def crear_resolucion(self):
        pantalla = ttk.Frame(self.pestanas, padding=14)
        self.pestanas.add(pantalla, text="Resolver y recomendar")
        formulario = ttk.Frame(pantalla, style="Card.TFrame", padding=17, width=330)
        formulario.pack(side="left", fill="y", padx=(0, 14))
        formulario.pack_propagate(False)
        salida = ttk.Frame(pantalla, style="Card.TFrame", padding=17)
        salida.pack(side="left", fill="both", expand=True)
        ttk.Label(formulario, text="Instancia", style="Title.TLabel").pack(anchor="w")
        selector = ttk.Combobox(formulario, textvariable=self.caso, values=list(self.casos),
                                 state="readonly")
        selector.pack(fill="x", pady=(5, 6))
        selector.bind("<<ComboboxSelected>>", self.cargar_caso)
        for etiqueta, variable in (("Pesos en lista JSON", self.pesos),
                                    ("Valores en lista JSON", self.valores),
                                    ("Capacidad máxima (W)", self.capacidad)):
            ttk.Label(formulario, text=etiqueta, style="Card.TLabel").pack(anchor="w", pady=(5, 1))
            ttk.Entry(formulario, textvariable=variable).pack(fill="x")
        ttk.Combobox(formulario, textvariable=self.modo, values=MODOS, state="readonly").pack(
            fill="x", pady=(10, 5))
        ttk.Button(formulario, text="Resolver instancia", style="Accent.TButton",
                   command=self.resolver).pack(fill="x")
        ttk.Separator(formulario).pack(fill="x", pady=11)

        ttk.Label(formulario, text="Agente de reglas", style="Title.TLabel").pack(anchor="w")
        ttk.Label(formulario, text="Prioridad", style="Card.TLabel").pack(anchor="w", pady=(4, 1))
        ttk.Combobox(formulario, textvariable=self.prioridad, values=("tiempo", "memoria"),
                     state="readonly").pack(fill="x")
        limites = ttk.Frame(formulario, style="Card.TFrame")
        limites.pack(fill="x", pady=(5, 5))
        for etiqueta, variable in (("Máximo (ms)", self.max_ms), ("Máximo (KiB)", self.max_kib)):
            campo = ttk.Frame(limites, style="Card.TFrame")
            campo.pack(side="left", fill="x", expand=True, padx=(0, 5))
            ttk.Label(campo, text=etiqueta, style="Card.TLabel").pack(anchor="w")
            ttk.Entry(campo, textvariable=variable, width=10).pack(fill="x")
        ttk.Button(formulario, text="Consultar evidencia", command=self.consultar).pack(fill="x")

        ttk.Label(salida, text="Solución óptima", style="Title.TLabel").pack(anchor="w")
        resumen = ttk.Label(salida, textvariable=self.resumen, style="Detail.TLabel",
                             justify="left", wraplength=515)
        resumen.pack(fill="x", pady=(5, 12))
        paquete, self.tabla_resultados = crear_tabla(salida, (
            ("indice", "Índice", 65, "center"),
            ("peso", "Peso", 75, "center"),
            ("beneficio", "Beneficio", 85, "center"),
            ("metodos", "Seleccionado por", 182, "w"),
        ), 7)
        paquete.pack(fill="both", expand=True)
        ttk.Label(salida, text="Recomendación con mediciones", style="Title.TLabel").pack(
            anchor="w", pady=(12, 5))
        decision = ttk.Label(salida, textvariable=self.recomendacion, style="Detail.TLabel",
                              justify="left", wraplength=515)
        decision.pack(fill="x", pady=(0, 3))
        salida.bind("<Configure>", lambda evento: self.ajustar_lineas(evento, resumen, decision))

    def crear_mediciones(self):
        pantalla = ttk.Frame(self.pestanas, style="Card.TFrame", padding=(15, 10))
        self.pestanas.add(pantalla, text="Comparación medida")
        acciones = ttk.Frame(pantalla, style="Card.TFrame")
        acciones.pack(side="bottom", fill="x", pady=(7, 0))
        self.boton_medir = ttk.Button(acciones, text="Repetir mediciones",
                                      style="Accent.TButton", command=self.repetir_mediciones)
        self.boton_medir.pack(side="left")
        ttk.Button(acciones, text="Usar serie incluida",
                   command=lambda: self.cargar_serie(CSV_INCLUIDO)).pack(side="left", padx=7)
        ttk.Button(acciones, text="Exportar gráfica", command=self.exportar_grafica).pack(side="right")
        contenedor, self.tabla_medidas = crear_tabla(pantalla, (
            ("caso", "Caso", 180, "w"), ("n", "n", 52, "center"), ("w", "W", 60, "center"),
            ("optimo", "Óptimo", 70, "center"), ("base", "Original (ms)", 120, "e"),
            ("reducida", "Reducida (ms)", 120, "e"), ("tiempo", "Mejora tiempo", 116, "e"),
            ("memoria", "Mejora memoria", 122, "e"),
        ), 5)
        contenedor.pack(side="bottom", fill="x")
        nota = "Familia holgada · W aumenta con n · ejes logarítmicos"
        ttk.Label(pantalla, text=nota, style="Detail.TLabel").pack(side="bottom", pady=(2, 8))
        self.figura = Figure(figsize=(9.5, 3.8), layout="constrained")
        self.grafica = FigureCanvasTkAgg(self.figura, master=pantalla)
        self.grafica.get_tk_widget().pack(fill="both", expand=True)

    @staticmethod
    def ajustar_lineas(evento, *etiquetas):
        for etiqueta in etiquetas:
            etiqueta.configure(wraplength=max(240, evento.width - 36))

    def cargar_caso(self, evento=None):
        pesos, valores, capacidad = self.casos[self.caso.get()]
        self.pesos.set(json.dumps(pesos))
        self.valores.set(json.dumps(valores))
        self.capacidad.set(str(capacidad))
        self.invalidar_instancia()

    def invalidar_instancia(self, *_):
        self.vaciar_resultado()
        self.invalidar_recomendacion()

    def invalidar_recomendacion(self, *_):
        self.recomendacion.set("Consulta la evidencia para esta entrada y los límites elegidos.")

    def entrada(self):
        pesos = json.loads(self.pesos.get())
        valores = json.loads(self.valores.get())
        capacidad = int(self.capacidad.get())
        validar_entrada(pesos, valores, capacidad)
        return pesos, valores, capacidad

    def vaciar_resultado(self):
        self.tabla_resultados.delete(*self.tabla_resultados.get_children())
        self.resumen.set("Ejecuta la instancia para ver el beneficio y los paquetes elegidos.")

    def resolver(self):
        self.vaciar_resultado()
        try:
            pesos, valores, capacidad = self.entrada()
            carga_factible = [peso for peso in pesos if peso <= capacidad]
            capacidad_reducida = min(capacidad, sum(carga_factible))
            algoritmos = (
                (MODOS[1], programacion_dinamica, len(pesos), capacidad),
                (MODOS[2], programacion_dinamica_optimizada, len(carga_factible), capacidad_reducida),
            )
            selecciones = {}
            resumenes = []
            for nombre, funcion, n, w in algoritmos:
                if self.modo.get() not in (MODOS[0], nombre):
                    continue
                if n and w and (n + 1) * (w + 1) > MAX_CELDAS:
                    resumenes.append(f"{nombre} · supera el límite del panel de {MAX_CELDAS:,} celdas.")
                    continue
                resultado = funcion(pesos, valores, capacidad)
                resumenes.append(f"{nombre} · beneficio {resultado['beneficio_maximo']} · "
                                 f"peso {resultado['peso_total']} de {capacidad}")
                for indice in resultado["objetos_seleccionados"]:
                    selecciones.setdefault(indice, []).append(nombre)
            self.resumen.set("\n".join(resumenes))
            for i, nombres in sorted(selecciones.items()):
                metodo = "Ambas versiones" if len(nombres) == 2 else nombres[0]
                self.tabla_resultados.insert("", "end", values=(i, pesos[i], valores[i], metodo))
            self.consultar()
        except (ValueError, TypeError, OverflowError, MemoryError) as error:
            self.resumen.set(f"Entrada rechazada. {error or 'Recursos insuficientes.'}")
            self.recomendacion.set("Corrige la instancia para consultar la evidencia.")

    def consultar(self):
        try:
            entrada = self.entrada()
            t = self.max_ms.get().strip().replace(",", ".") or None
            m = self.max_kib.get().strip().replace(",", ".") or None
            decision = recomendar(*entrada, self.archivo, prioridad=self.prioridad.get(),
                                  max_ms=t, max_kib=m, permitir_umbrales=True)
            explicacion = decision["explicacion"]
            metodo = decision["estrategia"]
            if metodo in NOMBRES_METODOS:
                explicacion = explicacion.replace(metodo, NOMBRES_METODOS[metodo])
            self.recomendacion.set(explicacion)
        except (OSError, TypeError, ValueError, OverflowError) as error:
            self.recomendacion.set(f"Consulta rechazada. {error}")

    def cargar_serie(self, ruta):
        pares = cargar_pares(ruta)
        self.archivo = ruta
        dibujar_escalabilidad(pares, self.figura)
        self.grafica.draw_idle()
        self.tabla_medidas.delete(*self.tabla_medidas.get_children())
        for nombre, (base, reducida) in pares.items():
            caso = ETIQUETAS_CASOS.get(nombre, "Capacidad holgada")
            self.tabla_medidas.insert("", "end", values=(
                caso, base["n"], base["capacidad"], base["optimo_referencia"],
                numero(base["tiempo_ms"], 5), numero(reducida["tiempo_ms"], 5),
                numero(reducida["mejora_tiempo_pct"], 1) + " %",
                numero(reducida["mejora_memoria_pct"], 1) + " %",
            ))
        self.estado.set(f"Serie activa · {ruta.name} · {len(pares)} casos comparados")
        self.consultar()

    def repetir_mediciones(self):
        try:
            self.proceso_medicion = subprocess.Popen(
                [sys.executable, "-m", "optimizacion.comparar", "--salida", str(SALIDA_LOCAL)],
                cwd=Path(__file__).resolve().parent, stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE, text=True, errors="replace",
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            self.estado.set("Midiendo ambas versiones en segundo plano…")
            self.boton_medir.state(["disabled"])
            self.ventana.after(200, self.comprobar_medicion)
        except OSError as error:
            self.estado.set(f"La medición no pudo iniciar. {error}")

    def comprobar_medicion(self):
        if self.proceso_medicion.poll() is None:
            self.ventana.after(200, self.comprobar_medicion)
            return
        _, errores = self.proceso_medicion.communicate()
        if self.proceso_medicion.returncode == 0:
            self.cargar_serie(SALIDA_LOCAL)
        else:
            detalle = errores.strip().splitlines()
            self.estado.set(f"La medición falló. {detalle[-1] if detalle else 'Sin detalle disponible.'}")
        self.proceso_medicion = None
        self.boton_medir.state(["!disabled"])

    def exportar_grafica(self):
        destino = filedialog.asksaveasfilename(parent=self.ventana, defaultextension=".png",
                                               initialfile="comparacion_dp.png",
                                               filetypes=[("Imagen PNG", "*.png")])
        if destino:
            try:
                exportar(self.archivo, destino)
                self.estado.set(f"Gráfica exportada · {destino}")
            except OSError as error:
                self.estado.set(f"La gráfica no se pudo guardar. {error}")


def iniciar():
    ventana = tk.Tk()
    PanelMochila(ventana)
    ventana.mainloop()
