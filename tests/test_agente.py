"""Pruebas de decisión del agente determinista con evidencia real de CSV."""
import csv
import tempfile
import unittest
from pathlib import Path

from agente.agente_reglas import (
    CSV_EMISIONES,
    CSV_INCLUIDO,
    CSV_RESULTADOS,
    recomendar,
    recomendar_sistema,
)
from experimentacion.optimizacion import CASO_LIMITE, CASO_NORMAL


class PruebasAgente(unittest.TestCase):
    def setUp(self):
        with CSV_INCLUIDO.open(encoding="utf-8", newline="") as archivo:
            self.filas = [f for f in csv.DictReader(archivo) if f["caso"] == "normal"]

    def test_normal_prioridades(self):
        for prioridad, claves in (("tiempo", ("tiempo_ms", "memoria_kib")),
                                  ("memoria", ("memoria_kib", "tiempo_ms"))):
            esperada = min(self.filas, key=lambda f: (float(f[claves[0]]), float(f[claves[1]]), f["estrategia"]))
            res = recomendar(*CASO_NORMAL, prioridad=prioridad)
            self.assertEqual(res["estrategia"], esperada["estrategia"])
            self.assertIn("beneficio 70", res["explicacion"])

    def test_limite_capacidad_cero(self):
        res = recomendar(*CASO_LIMITE)
        self.assertIsNotNone(res["estrategia"])
        self.assertIn("beneficio 0 igual al óptimo", res["explicacion"])

    def test_invalida_se_rechaza_antes_de_leer_metricas(self):
        for entrada in (([-1], [8], 5), ([2], [8], -1)):
            with self.assertRaises(ValueError):
                recomendar(*entrada, archivo="archivo_inexistente.csv")

    def test_sin_evidencia_para_otra_instancia_del_mismo_tamano(self):
        self.assertIsNone(recomendar([2, 3, 4, 5], [31, 40, 50, 60], 5)["estrategia"])

    def test_presupuestos(self):
        self.assertIsNone(recomendar(*CASO_NORMAL, max_kib=0)["estrategia"])
        self.assertIsNone(recomendar(*CASO_NORMAL, max_ms=0)["estrategia"])
        elegida = min(self.filas, key=lambda f: float(f["memoria_kib"]))
        limite = float(elegida["memoria_kib"])
        res = recomendar(*CASO_NORMAL, max_kib=limite)
        self.assertTrue(any(f["estrategia"] == res["estrategia"] and float(f["memoria_kib"]) <= limite
                            for f in self.filas))
        for invalido in (-1, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                recomendar(*CASO_NORMAL, max_ms=invalido)

    def consultar_filas(self, filas):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "medidas.csv"
            with ruta.open("w", encoding="utf-8", newline="") as archivo:
                escritor = csv.DictWriter(archivo, fieldnames=self.filas[0])
                escritor.writeheader()
                escritor.writerows(filas)
            return recomendar(*CASO_NORMAL, ruta)

    def test_descartar_incompletos_y_suboptimos(self):
        # Alteraciones deliberadas para comprobar el filtro, solo en un CSV temporal.
        filas = [dict(self.filas[0], estado="incompleta", tiempo_ms=""),
                 dict(self.filas[1], beneficio="60")]
        self.assertIsNone(self.consultar_filas(filas)["estrategia"])

    def test_series_y_referencias_incompatibles(self):
        for cambio in ({"serie": "otra"}, {"optimo_referencia": "71"}):
            with self.assertRaises(ValueError):
                self.consultar_filas([self.filas[0], dict(self.filas[1], **cambio)])

    def test_umbrales_reales_escenarios_sistema(self):
        """Valida las reglas por umbrales reales cuando no hay huella SHA-256 exacta."""
        # 1. Caso límite nuevo (W=0): debe elegir DP base sin sobrecarga de filtrado
        res_lim = recomendar_sistema([3, 5, 7], [10, 20, 30], 0)
        self.assertEqual(res_lim["estrategia"], "programacion_dinamica")
        self.assertIn("caso límite", res_lim["explicacion"])

        # 2. Instancia nueva con capacidad holgada e ítems inviables -> DP optimizada
        res_holg = recomendar_sistema([5, 500, 10, 600, 15, 700, 20, 800], [10, 20, 30, 40, 50, 60, 70, 80], 100)
        self.assertEqual(res_holg["estrategia"], "programacion_dinamica_optimizada")
        self.assertIn("reducción de matriz", res_holg["explicacion"])

        # 3. Instancia nueva ajustada pequeña (n=8 < 15) -> DP base
        res_aj = recomendar_sistema([4, 5, 6, 7, 8, 9, 10, 11], [10, 12, 14, 16, 18, 20, 22, 24], 20)
        self.assertEqual(res_aj["estrategia"], "programacion_dinamica")
        self.assertIn("carga ajustada", res_aj["explicacion"])

        # 4. Instancia pequeña (n <= 12) con capacidad enorme > max W medida en DP -> Fuerza Bruta
        if CSV_EMISIONES.exists():
            res_fb = recomendar_sistema([1000, 1500, 2000, 2500, 3000], [10, 20, 30, 40, 50], 5000)
            self.assertEqual(res_fb["estrategia"], "fuerza_bruta")
            self.assertIn("emisiones.csv", res_fb["explicacion"])

        # 5. Presupuesto imposible -> abstención explicada
        res_sin = recomendar_sistema([4, 5, 6, 7, 8, 9, 10, 11], [10, 12, 14, 16, 18, 20, 22, 24], 20, max_ms=0)
        self.assertIsNone(res_sin["estrategia"])

    def test_recomendacion_backtracking_desde_resultados_csv(self):
        """Verifica que el agente recomienda backtracking con base en resultados.csv."""
        if not CSV_RESULTADOS.exists():
            self.skipTest("resultados.csv no encontrado")

        # Instancia ajustada con n >= 15 (todos caben, suma > W): BT domina en tiempo y memoria en resultados.csv
        pesos_16 = [5 + (i % 7) for i in range(16)]
        valores_16 = [10 + 3 * i for i in range(16)]
        res_bt = recomendar_sistema(pesos_16, valores_16, 60, prioridad="tiempo")
        self.assertEqual(res_bt["estrategia"], "backtracking")
        self.assertIn("resultados.csv", res_bt["explicacion"])

        # Instancia con n=12 y prioridad memoria -> BT (3.20 KiB vs 8.13 KiB de DP en resultados.csv)
        pesos_12 = [4 + (i % 5) for i in range(12)]
        valores_12 = [15 + 2 * i for i in range(12)]
        res_bt_mem = recomendar_sistema(pesos_12, valores_12, 30, prioridad="memoria")
        self.assertEqual(res_bt_mem["estrategia"], "backtracking")
        self.assertIn("resultados.csv", res_bt_mem["explicacion"])

        # Instancia mediana n=20 con capacidad enorme > max W medida en DP -> BT por O(n) espacial
        pesos_20 = [300 + i * 10 for i in range(20)]
        valores_20 = [50 + i * 5 for i in range(20)]
        res_bt_w = recomendar_sistema(pesos_20, valores_20, 3000)
        self.assertEqual(res_bt_w["estrategia"], "backtracking")
        self.assertIn("resultados.csv", res_bt_w["explicacion"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
