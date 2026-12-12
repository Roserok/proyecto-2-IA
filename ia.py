# Busqueda minimax con azar hasta el final de la partida.
from __future__ import annotations

from fractions import Fraction
from time import perf_counter

from juego import Juego


class MinimaxAzar:
    # MAX es el PNJ y MIN es la persona.

    def __init__(self, juego: Juego):
        self.juego = juego
        self.cache: dict[tuple, Fraction] = {}
        self.nodos = 0

    def valor(self, estado: tuple) -> Fraction:
        self.nodos += 1
        # Reutiliza valores exactos de estados ya resueltos.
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
        # Suma los valores de cada resultado segun su probabilidad exacta.
        desenlaces = self.juego.desenlaces(estado, accion)
        if len(desenlaces) > 1:
            self.nodos += 1  # Nodo de azar.
        valor = Fraction()
        for probabilidad, siguiente, _ in desenlaces:
            valor += probabilidad * self.valor(siguiente)
        return valor

    def analizar_acciones(self, estado: tuple) -> tuple[list[tuple[str, Fraction]], int, float]:
        # Cuenta las visitas y mide el tiempo de esta decision.
        inicio = perf_counter()
        antes = self.nodos
        self.nodos += 1  # Estado actual.
        valores = [(accion, self.valor_accion(estado, accion)) for accion in self.juego.acciones_legales(estado)]
        return valores, self.nodos - antes, perf_counter() - inicio

    def mejor_accion_pnj(self, estado: tuple) -> tuple[str, list[tuple[str, Fraction]], int, float]:
        valores, nodos, segundos = self.analizar_acciones(estado)
        # max conserva la primera accion cuando hay empate.
        mejor_accion, _ = max(valores, key=lambda par: par[1])
        return mejor_accion, valores, nodos, segundos

    def mejor_accion_persona(self, estado: tuple) -> str:
        valores, _, _ = self.analizar_acciones(estado)
        mejor_accion, _ = min(valores, key=lambda par: par[1])
        return mejor_accion


def accion_voraz(juego: Juego, estado: tuple, es_pnj: bool) -> str:
    # El voraz compara solo el resultado inmediato esperado.
    acciones = juego.acciones_legales(estado)

    def puntaje(accion: str) -> Fraction:
        total = Fraction()
        for probabilidad, siguiente, _ in juego.desenlaces(estado, accion):
            terminal = juego.utilidad_terminal(siguiente)
            valor = juego.puntaje_inmediato(siguiente) if terminal is None else Fraction(terminal)
            total += probabilidad * valor
        return total

    elegir = max if es_pnj else min
    return elegir(acciones, key=puntaje)

