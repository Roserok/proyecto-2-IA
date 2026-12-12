# Experimentos con estrategias minimax, voraz y al azar.
from __future__ import annotations

import argparse
import random
from collections import Counter
from fractions import Fraction

from ia import MinimaxAzar, accion_voraz
from interfaz import formato
from juego import CriptaNigromante, EmboscadaPuente, Juego, tirar_dado


def elegir_estrategia(nombre: str, juego: Juego, estado: tuple, ia: MinimaxAzar, rng: random.Random) -> str:
    es_pnj = juego.juega_pnj(estado)
    if nombre == "minimax":
        return ia.mejor_accion_pnj(estado)[0] if es_pnj else ia.mejor_accion_persona(estado)
    if nombre == "voraz":
        return accion_voraz(juego, estado, es_pnj)
    return rng.choice(juego.acciones_legales(estado))


def simular(juego: Juego, persona: str, pnj: str, partidas: int, semilla: int) -> Counter:
    # La semilla permite repetir los dados y las decisiones al azar.
    rng = random.Random(semilla)
    ia = MinimaxAzar(juego)
    resultados: Counter = Counter()
    for _ in range(partidas):
        estado = juego.inicial()
        while juego.utilidad_terminal(estado) is None:
            politica = pnj if juego.juega_pnj(estado) else persona
            accion = elegir_estrategia(politica, juego, estado, ia, rng)
            estado, _ = tirar_dado(juego.desenlaces(estado, accion), rng)
        resultados[juego.utilidad_terminal(estado)] += 1
    return resultados


def experimento_uno(juego: Juego) -> None:
    ia = MinimaxAzar(juego)
    estado = juego.inicial()
    print(f"\n=== Experimento 1: {juego.nombre} ===")
    print("Valor inicial:", formato(ia.valor(estado)))
    for accion in juego.acciones_legales(estado):
        print(f"  {accion}: {formato(ia.valor_accion(estado, accion))}")


def experimento_dos(juego: Juego, partidas: int, semilla: int) -> None:
    ia = MinimaxAzar(juego)
    valor = ia.valor(juego.inicial())
    r = simular(juego, "minimax", "minimax", partidas, semilla)
    promedio = Fraction(r[1] - r[-1], partidas)
    print(f"\n=== Experimento 2: {juego.nombre} ({partidas} partidas) ===")
    print(f"Valor inicial exacto: {formato(valor)}")
    print(f"PNJ gana: {r[1]}, empata: {r[0]}, persona gana: {r[-1]}")
    print(f"Promedio observado: {formato(promedio)}")


def experimento_tres(juego: Juego, partidas: int, semilla: int) -> None:
    print(f"\n=== Experimento 3: {juego.nombre} ({partidas} por combinación) ===")
    for indice_persona, persona in enumerate(("azar", "voraz")):
        for indice_pnj, pnj in enumerate(("minimax", "voraz", "azar")):
            # Semillas fijas para reproducir cada combinacion.
            r = simular(juego, persona, pnj, partidas, semilla + 100 * indice_persona + indice_pnj)
            print(f"Persona {persona:6s} vs PNJ {pnj:7s}: PNJ {r[1]:4d}, empates {r[0]:4d}, persona {r[-1]:4d}")


def cantidad_positiva(texto: str) -> int:
    cantidad = int(texto)
    if cantidad < 1:
        raise argparse.ArgumentTypeError("la cantidad de partidas debe ser mayor que cero")
    return cantidad


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--escenario", choices=("1", "2", "ambos"), default="ambos")
    parser.add_argument("--semilla", type=int, default=51)
    parser.add_argument("--minimax-partidas", type=cantidad_positiva, default=10_000)
    parser.add_argument("--comparacion-partidas", type=cantidad_positiva, default=1_000)
    args = parser.parse_args()
    juegos = {"1": CriptaNigromante(), "2": EmboscadaPuente()}
    escenarios = tuple(juegos) if args.escenario == "ambos" else (args.escenario,)
    for opcion in escenarios:
        juego = juegos[opcion]
        experimento_uno(juego)
        experimento_dos(juego, args.minimax_partidas, args.semilla)
        experimento_tres(juego, args.comparacion_partidas, args.semilla)


if __name__ == "__main__":
    main()
