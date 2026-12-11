from fractions import Fraction
from random import Random
from unittest import TestCase

from ia import MinimaxAzar, accion_voraz
from juego import CriptaNigromante, EmboscadaPuente, tirar_dado


class PruebasCripta(TestCase):
    def test_un_fallo_conserva_el_escudo_del_objetivo(self):
        juego = CriptaNigromante()
        ataques = (
            ("Golpe sagrado", (0, 12, 11, False, True, True, True), (1, 12, 8, False, False, True, True)),
            ("Maldición", (1, 12, 11, True, False, True, True), (2, 9, 11, False, False, True, True)),
        )
        for accion, estado, acierto in ataques:
            with self.subTest(accion=accion):
                ramas = juego.desenlaces(estado, accion)
                fallo = (estado[0] + 1, *estado[1:])
                self.assertEqual([siguiente for _, siguiente, _ in ramas], [fallo] * 3 + [acierto] * 3)
                self.assertEqual([p for p, _, _ in ramas], [Fraction(1, 6)] * 6)

    def test_un_golpe_absorbido_gasta_el_escudo(self):
        juego = CriptaNigromante()
        estado = (1, 12, 11, True, False, True, True)
        _, siguiente, _ = juego.desenlaces(estado, "Rayo")[0]
        self.assertEqual(siguiente, (2, 12, 11, False, False, True, True))

    def test_drenar_recupera_solo_la_vida_que_perdio_el_paladin(self):
        juego = CriptaNigromante()
        estado = (1, 2, 5, False, False, True, True)
        _, siguiente, _ = juego.desenlaces(estado, "Drenar vida")[-1]
        self.assertEqual(siguiente, (2, 0, 7, False, False, True, False))
        self.assertEqual(juego.utilidad_terminal(siguiente), 1)


class PruebasDecisiones(TestCase):
    def test_voraz_toma_una_victoria_inmediata_segura(self):
        casos = (
            (CriptaNigromante(), (4, 10, 1, False, False, True, True), "Espada"),
            (EmboscadaPuente(), (4, 1, 3, 0, 3, 7, 4), "Mover derecha"),
        )
        for juego, estado, accion in casos:
            with self.subTest(escenario=juego.nombre):
                self.assertEqual(accion_voraz(juego, estado, False), accion)

    def test_valores_iniciales_y_mejores_aperturas(self):
        casos = (
            (CriptaNigromante(), Fraction(27, 1024), "Golpe sagrado"),
            (EmboscadaPuente(), Fraction(-19, 576), "Correr"),
        )
        for juego, valor, accion in casos:
            with self.subTest(escenario=juego.nombre):
                ia = MinimaxAzar(juego)
                estado = juego.inicial()
                self.assertEqual(ia.valor(estado), valor)
                self.assertEqual(ia.mejor_accion_persona(estado), accion)

    def test_semilla_del_informe_muestra_las_caras_de_ambos_dados(self):
        juego = CriptaNigromante()
        azar = Random(315)
        estado = juego.inicial()
        estado, resultado = tirar_dado(juego.desenlaces(estado, "Golpe sagrado"), azar)
        self.assertEqual(resultado, "d6 = 4 (éxito)")
        estado, resultado = tirar_dado(juego.desenlaces(estado, "Drenar vida"), azar)
        self.assertEqual(resultado, "d4 = 4")
        self.assertEqual(estado, (2, 8, 9, False, False, True, False))
