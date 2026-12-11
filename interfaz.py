"""Interfaz de consola: no contiene reglas ni búsqueda."""
from __future__ import annotations

import random
from fractions import Fraction

from ia import MinimaxAzar
from juego import CriptaNigromante, EmboscadaPuente, Juego, tirar_dado


DESCRIPCIONES_CRIPTA = {
    "Espada": "hace entre 1 y 4 de daño; siempre acierta.",
    "Golpe sagrado": "con 4, 5 o 6 en un dado de 6 caras hace 6 de daño; si no, falla.",
    "Escudo": "reduce en 3 el próximo daño recibido y luego se gasta.",
    "Poción": "recupera entre 3 y 6 PV, hasta 12; se usa una vez.",
}


def estado_cripta(estado: tuple) -> str:
    """Presenta la vida y los recursos de cada personaje."""
    _, paladin, nigromante, esc_p, esc_n, pocion, drenar = estado
    return "\n".join([
        "PALADÍN (tú)                 NIGROMANTE (PNJ)",
        f"Vida: {paladin}/12 PV                Vida: {nigromante}/11 PV",
        f"Escudo: {'activo' if esc_p else 'inactivo':<20} Escudo: {'activo' if esc_n else 'inactivo'}",
        f"Poción: {'disponible' if pocion else 'usada':<20} Drenar vida: {'disponible' if drenar else 'usado'}",
    ])


def efecto_cripta(antes: tuple, despues: tuple, accion: str) -> str:
    """Describe los cambios reales de PV y escudo a partir de ambos estados."""
    if accion == "Escudo":
        return "El escudo queda activo."
    if accion == "Poción":
        return f"El paladín recuperó {despues[1] - antes[1]} PV (máximo 12)."
    if accion in ("Espada", "Golpe sagrado"):
        objetivo, indice, escudo = "El nigromante", 2, 4
    else:
        objetivo, indice, escudo = "El paladín", 1, 3
    dano = antes[indice] - despues[indice]
    detalle = f"{objetivo} recibió {dano} de daño."
    if antes[escudo] and not despues[escudo]:
        detalle += " El escudo redujo el golpe y se gastó."
    if accion == "Drenar vida":
        detalle += f" El nigromante recuperó {despues[2] - antes[2]} PV (máximo 11)."
    return detalle


def tablero_puente(estado: tuple) -> str:
    """Representa las posiciones y la columna de salida del puente."""
    _, fila_e, columna_e, fila_g, columna_g, _, _ = estado
    lineas = ["          Columnas", "          1  2  3  4  5 (salida)"]
    for fila in range(3):
        casillas = []
        for columna in range(5):
            if (fila, columna) == (fila_e, columna_e):
                casilla = "E"
            elif (fila, columna) == (fila_g, columna_g):
                casilla = "G"
            else:
                casilla = "S" if columna == 4 else "."
            casillas.append(casilla)
        lineas.append(f"Fila {fila + 1}    " + "  ".join(casillas))
    lineas.append("E = exploradora | G = goblin | S = salida | . = casilla libre")
    return "\n".join(lineas)


def jugar_consola(juego: Juego, semilla: int) -> None:
    azar = random.Random(semilla)
    ia = MinimaxAzar(juego)
    estado = juego.inicial()
    print(f"\n{juego.nombre}. Semilla: {semilla}")
    while juego.utilidad_terminal(estado) is None:
        turno = estado[0] + 1
        if isinstance(juego, CriptaNigromante):
            quien = "Turno del nigromante (PNJ)" if juego.juega_pnj(estado) else "Tu turno"
            print(f"\nTURNO {turno} DE 6 — {quien}\n\n{estado_cripta(estado)}")
        else:
            print(f"\nTurno {turno}/6 | {juego.describir(estado)}")
        if isinstance(juego, EmboscadaPuente):
            print(tablero_puente(estado))
        if juego.juega_pnj(estado):
            elegida, valores, nodos, segundos = ia.mejor_accion_pnj(estado)
            print("PNJ (MAX):")
            for accion, valor in valores:
                print(f"  {accion}: {formato(valor)}")
            print(f"  Elige: {elegida} | nodos recorridos: {nodos} | tiempo: {segundos:.6f} s")
        else:
            legales = juego.acciones_legales(estado)
            print("Acciones legales:")
            for i, accion in enumerate(legales, 1):
                descripcion = f" — {DESCRIPCIONES_CRIPTA[accion]}" if isinstance(juego, CriptaNigromante) else ""
                print(f"  {i}. {accion}{descripcion}")
            while True:
                try:
                    indice = int(input("Elija una acción: ")) - 1
                except ValueError:
                    indice = -1
                if 0 <= indice < len(legales):
                    elegida = legales[indice]
                    break
                print("Opción inválida; escoja un número de la lista.")
        anterior = estado
        estado, resultado = tirar_dado(juego.desenlaces(estado, elegida), azar)
        resultado_visible = resultado.replace("d4 =", "dado de 4 caras =").replace("d6 =", "dado de 6 caras =")
        print(f"Acción: {elegida}. Resultado: {resultado_visible}.")
        if isinstance(juego, CriptaNigromante):
            print(efecto_cripta(anterior, estado, elegida))
    final = juego.utilidad_terminal(estado)
    if isinstance(juego, CriptaNigromante):
        print(f"\nESTADO FINAL\n{estado_cripta(estado)}")
    else:
        print(f"\nEstado final | {juego.describir(estado)}")
    if isinstance(juego, EmboscadaPuente):
        print(tablero_puente(estado))
    print({1: "Gana el PNJ.", -1: "Gana la persona.", 0: "Empate."}[final])


def formato(valor: Fraction) -> str:
    return str(valor) if valor.denominator == 1 else f"{valor} ({float(valor):.4f})"

