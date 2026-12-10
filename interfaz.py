"""Interfaz de consola: no contiene reglas ni búsqueda."""
from __future__ import annotations

import random
from fractions import Fraction

from ia import MinimaxAzar
from juego import Juego


def _elegir_desenlace(desenlaces, azar: random.Random):
    r = azar.random()
    acumulada = 0.0
    for p, estado, texto in desenlaces:
        acumulada += float(p)
        if r < acumulada:
            return estado, texto
    return desenlaces[-1][1], desenlaces[-1][2]


def jugar_consola(juego: Juego, semilla: int) -> None:
    azar = random.Random(semilla)
    ia = MinimaxAzar(juego)
    estado = juego.inicial()
    print(f"\n{juego.nombre}. Semilla: {semilla}")
    while juego.utilidad_terminal(estado) is None:
        print("\n" + juego.describir(estado))
        legales = juego.acciones_legales(estado)
        if juego.juega_pnj(estado):
            elegida, valores, nodos, segundos = ia.mejor_accion_pnj(estado)
            print("PNJ (MAX):")
            for accion, valor in valores:
                print(f"  {accion}: {formato(valor)}")
            print(f"  Elige: {elegida} | nodos recorridos: {nodos} | tiempo: {segundos:.4f} s")
        else:
            print("Acciones legales:")
            for i, accion in enumerate(legales, 1):
                print(f"  {i}. {accion}")
            while True:
                try:
                    indice = int(input("Elija una acción: ")) - 1
                    if not 0 <= indice < len(legales):
                        raise IndexError
                    elegida = legales[indice]
                    break
                except (ValueError, IndexError):
                    print("Opción inválida; escoja un número de la lista.")
        estado, resultado = _elegir_desenlace(juego.desenlaces(estado, elegida), azar)
        print(f"Acción: {elegida}. Resultado: {resultado}.")
    final = juego.utilidad_terminal(estado)
    print("\n" + juego.describir(estado))
    print({1: "Gana el PNJ.", -1: "Gana la persona.", 0: "Empate."}[final])


def formato(valor: Fraction) -> str:
    return str(valor) if valor.denominator == 1 else f"{valor} ({float(valor):.4f})"

