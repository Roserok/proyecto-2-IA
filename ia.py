"""Expectiminimax completo, sin poda ni función de evaluación."""
from __future__ import annotations

from fractions import Fraction
from time import perf_counter

from juego import Juego


class MinimaxAzar:
    """MAX es el PNJ y MIN es la persona; los valores son fracciones exactas."""

    def __init__(self, juego: Juego):
        self.juego = juego
        self.cache: dict[tuple, Fraction] = {}
        self.nodos = 0

    def valor(self, estado: tuple) -> Fraction:
        self.nodos += 1
        if estado in self.cache:
            return self.cache[estado]
        terminal = self.juego.utilidad_terminal(estado)
        if terminal is not None:
            resultado = Fraction(terminal)
        else:
            valores = [self.valor_accion(estado, accion) for accion in self.juego.acciones_legales(estado)]
            resultado = max(valores) if self.juego.juega_pnj(estado) else min(valores)
        self.cache[estado] = resultado
        return resultado

    def valor_accion(self, estado: tuple, accion: str) -> Fraction:
        return sum((probabilidad * self.valor(siguiente) for probabilidad, siguiente, _ in self.juego.desenlaces(estado, accion)), Fraction())

    def analizar_acciones(self, estado: tuple) -> tuple[list[tuple[str, Fraction]], int, float]:
        """Valores, nodos recorridos y segundos, con desempate por orden legal."""
        inicio = perf_counter()
        antes = self.nodos
        valores = [(accion, self.valor_accion(estado, accion)) for accion in self.juego.acciones_legales(estado)]
        return valores, self.nodos - antes, perf_counter() - inicio

    def mejor_accion_pnj(self, estado: tuple) -> tuple[str, list[tuple[str, Fraction]], int, float]:
        valores, nodos, segundos = self.analizar_acciones(estado)
        mejor = max(v for _, v in valores)
        return next(a for a, v in valores if v == mejor), valores, nodos, segundos

    def mejor_accion_persona(self, estado: tuple) -> str:
        valores, _, _ = self.analizar_acciones(estado)
        minimo = min(v for _, v in valores)
        return next(a for a, v in valores if v == minimo)


def accion_voraz(juego: Juego, estado: tuple, es_pnj: bool) -> str:
    """Estrategia pedida: elige por el efecto inmediato esperado, sin mirar más turnos."""
    acciones = juego.acciones_legales(estado)

    def puntaje(accion: str) -> Fraction:
        # Evalúa PV/posición justo después de actuar, desde el punto de vista del PNJ.
        total = Fraction()
        for p, s, _ in juego.desenlaces(estado, accion):
            if juego.utilidad_terminal(s) is not None:
                valor = Fraction(juego.utilidad_terminal(s))
            elif len(s) == 7 and juego.nombre.startswith("Opción 1"):
                valor = Fraction(s[2] - s[1])
            else:
                # En el puente prioriza impedir el avance y conservar vida.
                valor = Fraction((4 - s[2]) * 3 + s[6] - s[5])
            total += p * valor
        return total

    pares = [(a, puntaje(a)) for a in acciones]
    objetivo = max(v for _, v in pares) if es_pnj else min(v for _, v in pares)
    return next(a for a, v in pares if v == objetivo)

