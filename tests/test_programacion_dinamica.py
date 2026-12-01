import random
import unittest

from algoritmos.fuerza_bruta import fuerza_bruta
from algoritmos.programacion_dinamica import programacion_dinamica
from algoritmos.programacion_dinamica_optimizada import programacion_dinamica_optimizada
from experimentacion.optimizacion import VERSIONES, comprobar


class PruebasMochila(unittest.TestCase):
    def test_ejemplo_guia(self):
        for funcion in VERSIONES:
            self.assertEqual(funcion([2, 3, 4, 5], [30, 40, 50, 60], 5),
                             {"beneficio_maximo": 70, "peso_total": 5, "objetos_seleccionados": [0, 1]})

    def test_casos_limite(self):
        for funcion in VERSIONES:
            for entrada in (([], [], 100), ([2], [5], 0), ([6, 7], [8, 9], 5),
                            ([1, 1], [0, 0], 2)):
                comprobar(funcion(*entrada), *entrada, 0)
            self.assertEqual(funcion([3, 3], [9, 9], 3)["objetos_seleccionados"], [0])
            self.assertEqual(funcion([2], [8], 4)["beneficio_maximo"], 8)

    def test_conservar_indices_y_entradas(self):
        pesos, valores = [15, 2, 20, 3], [200, 8, 250, 12]
        for funcion in VERSIONES:
            self.assertEqual(funcion(pesos, valores, 10)["objetos_seleccionados"], [1, 3])
        self.assertEqual(pesos, [15, 2, 20, 3])
        self.assertEqual(valores, [200, 8, 250, 12])

    def test_validacion(self):
        for funcion in VERSIONES:
            for datos in (([1], [], 5), ([0], [5], 1), ([-1], [5], 1), ([2], [-5], 1), ([], [], -1)):
                with self.assertRaises(ValueError):
                    funcion(*datos)
            for datos in (([True], [5], 2), ([1], [2.5], 3), ([1], [4], True), ((1,), [2], 3)):
                with self.assertRaises(TypeError):
                    funcion(*datos)

    def test_contra_subconjuntos_pequenos(self):
        # Oráculo exclusivo de prueba: sumas de subconjuntos para n <= 8.
        azar = random.Random(314159)
        for _ in range(100):
            n = azar.randrange(9)
            pesos = [azar.randint(1, 9) for _ in range(n)]
            valores = [azar.randint(0, 15) for _ in range(n)]
            capacidad = azar.randrange(22)
            sumas = [(0, 0)]
            for peso, valor in zip(pesos, valores):
                sumas += [(p + peso, v + valor) for p, v in sumas]
            optimo = max(v for p, v in sumas if p <= capacidad)
            base = programacion_dinamica(pesos, valores, capacidad)
            mejorada = programacion_dinamica_optimizada(pesos, valores, capacidad)
            comprobar(base, pesos, valores, capacidad, optimo)
            self.assertEqual(base, mejorada)

    def test_concordancia_con_fuerza_bruta(self):
        """Verifica que DP original, DP optimizada y Fuerza Bruta coinciden en optimalidad."""
        azar = random.Random(2026)
        for _ in range(30):
            n = azar.randint(0, 10)
            pesos = [azar.randint(1, 15) for _ in range(n)]
            valores = [azar.randint(0, 50) for _ in range(n)]
            capacidad = azar.randint(0, 40)

            res_fb = fuerza_bruta(pesos, valores, capacidad)
            res_dp = programacion_dinamica(pesos, valores, capacidad)
            res_opt = programacion_dinamica_optimizada(pesos, valores, capacidad)

            self.assertEqual(res_dp["beneficio_maximo"], res_fb["beneficio_maximo"])
            self.assertEqual(res_opt["beneficio_maximo"], res_fb["beneficio_maximo"])
            comprobar(res_dp, pesos, valores, capacidad, res_fb["beneficio_maximo"])
            comprobar(res_opt, pesos, valores, capacidad, res_fb["beneficio_maximo"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
