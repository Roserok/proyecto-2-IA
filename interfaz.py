# Presentacion y entrada de la partida por consola.
from __future__ import annotations

import random
from fractions import Fraction
from textwrap import fill

from ia import MinimaxAzar
from juego import CriptaNigromante, EmboscadaPuente, Juego, tirar_dado


ANCHO = 64
DESCRIPCIONES_ACCIONES = {
    "Espada": "Causa 1 a 4 de daño (d4).",
    "Golpe sagrado": "Causa 6 de daño si sale 4 o más (d6).",
    "Escudo": "Absorbe hasta 3 puntos del próximo golpe.",
    "Poción": "Cura 3 a 6 PV, hasta 12. Un solo uso.",
    "Correr": "Avanza 2 con d6 de 3 o más, si no 1.",
    "Atacar de cerca": "Causa 1 a 4 de daño a un rival adyacente.",
    "Disparar": "Causa 2 de daño si sale 4 o más (d6).",
    "Esperar": "Pasa el turno.",
}


def encabezado(titulo: str) -> None:
    barra = "=" * ANCHO
    print(f"\n{barra}\n{titulo}\n{barra}")


def seccion(titulo: str) -> None:
    print(f"\n{titulo}\n{'-' * ANCHO}")


def barra_vida(vida: int, maxima: int) -> str:
    barra = "#" * vida + "-" * (maxima - vida)
    return f"{vida:>2}/{maxima} PV [{barra}]"


def estado_cripta(estado: tuple) -> str:
    # Muestra la vida y los recursos de cada personaje.
    _, paladin, nigromante, esc_p, esc_n, pocion, drenar = estado
    escudo_paladin = "activo" if esc_p else "inactivo"
    escudo_nigromante = "activo" if esc_n else "inactivo"
    estado_pocion = "disponible" if pocion else "usada"
    estado_drenar = "disponible" if drenar else "usado"
    return "\n".join([
        f"  {'Paladín (tú)':<28} | Nigromante (PNJ)",
        f"  {barra_vida(paladin, 12):<28} | {barra_vida(nigromante, 11)}",
        f"  {'Escudo: ' + escudo_paladin:<28} | Escudo: {escudo_nigromante}",
        f"  {'Poción: ' + estado_pocion:<28} | Drenar vida: {estado_drenar}",
    ])


def efecto_cripta(antes: tuple, despues: tuple, accion: str) -> str:
    # Compara ambos estados para mostrar dano y curacion reales.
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
    elif dano == 0:
        detalle = "El ataque falló."
    if accion == "Drenar vida":
        detalle += f" El nigromante recuperó {despues[2] - antes[2]} PV (máximo 11)."
    return detalle


def tablero_puente(estado: tuple) -> str:
    # Dibuja las posiciones y la columna de salida.
    _, fila_e, columna_e, fila_g, columna_g, _, _ = estado
    borde = "        +" + "---+" * 5
    lineas = ["          1   2   3   4   5 (salida)", borde]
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
        lineas.append(f"Fila {fila + 1}  | " + " | ".join(casillas) + " |")
        lineas.append(borde)
    lineas.append("E = exploradora | G = goblin | S = salida | . = libre")
    return "\n".join(lineas)


def efecto_puente(antes: tuple, despues: tuple, accion: str, es_pnj: bool) -> str:
    """Describe el movimiento o daño que se ve en el tablero."""
    if accion == "Esperar":
        return "Pasa el turno."
    if accion == "Correr":
        avance = despues[2] - antes[2]
        unidad = "casilla" if avance == 1 else "casillas"
        return f"La exploradora avanzó {avance} {unidad} hacia la derecha."
    if accion.startswith("Mover "):
        fila, columna = despues[3:5] if es_pnj else despues[1:3]
        personaje = "El goblin" if es_pnj else "La exploradora"
        return f"{personaje} se movió a la fila {fila + 1}, columna {columna + 1}."
    objetivo, indice_vida = ("La exploradora", 5) if es_pnj else ("El goblin", 6)
    dano = antes[indice_vida] - despues[indice_vida]
    return f"{objetivo} recibió {dano} de daño." if dano else "El disparo falló."


def mostrar_estado(juego: Juego, estado: tuple) -> None:
    if isinstance(juego, CriptaNigromante):
        print(estado_cripta(estado))
    elif isinstance(juego, EmboscadaPuente):
        _, _, _, _, _, vida_e, vida_g = estado
        print(f"  {'Exploradora (tú)':<28} | Goblin (PNJ)")
        print(f"  {barra_vida(vida_e, 7):<28} | {barra_vida(vida_g, 4)}")
        print("\n" + tablero_puente(estado))
    else:
        print(juego.describir(estado))


def elegir_accion(legales: list[str]) -> str:
    seccion("Acciones disponibles")
    for numero, accion in enumerate(legales, 1):
        descripcion = DESCRIPCIONES_ACCIONES.get(accion, "")
        if accion.startswith("Mover "):
            descripcion = "Avanza 1 casilla en esa dirección."
        print(f"  {numero}. {accion:<17} {descripcion}".rstrip())
    print()
    while True:
        try:
            numero = int(input(f"Tu elección [1-{len(legales)}]: "))
        except ValueError:
            numero = 0
        if 1 <= numero <= len(legales):
            return legales[numero - 1]
        print(f"Escribe un número entre 1 y {len(legales)}.")


def jugar_consola(juego: Juego, semilla: int) -> None:
    azar = random.Random(semilla)
    ia = MinimaxAzar(juego)
    estado = juego.inicial()
    print(f"\n{juego.nombre} | Semilla: {semilla}")
    while juego.utilidad_terminal(estado) is None:
        turno = estado[0] + 1
        es_pnj = juego.juega_pnj(estado)
        quien = "Turno del PNJ" if es_pnj else "Tu turno"
        encabezado(f"TURNO {turno} DE 6 | {quien}")
        mostrar_estado(juego, estado)
        if es_pnj:
            elegida, valores, nodos, segundos = ia.mejor_accion_pnj(estado)
            seccion("Decisión del PNJ (MAX)")
            print(f"  {'Acción':<20} Valor esperado")
            for accion, valor in valores:
                marca = "  [elegida]" if accion == elegida else ""
                print(f"  {accion:<20} {formato(valor):<18}{marca}".rstrip())
            print(f"  Nodos recorridos: {nodos} | Tiempo: {segundos:.6f} s")
        else:
            elegida = elegir_accion(juego.acciones_legales(estado))
        anterior = estado
        estado, resultado = tirar_dado(juego.desenlaces(estado, elegida), azar)
        if elegida == "Correr":
            resultado = resultado.split(" (", 1)[0]
        tirada = resultado.replace("d4 =", "dado de 4 caras =").replace("d6 =", "dado de 6 caras =")
        seccion("Resultado del turno")
        print(f"  Acción: {elegida}")
        print(f"  Tirada: {tirada}")
        efecto = ""
        if isinstance(juego, CriptaNigromante):
            efecto = efecto_cripta(anterior, estado, elegida)
        elif isinstance(juego, EmboscadaPuente):
            efecto = efecto_puente(anterior, estado, elegida, es_pnj)
        if efecto:
            print(fill(efecto, width=ANCHO, initial_indent="  Efecto: ", subsequent_indent=" " * 10))
        if es_pnj:
            siguiente = "pasar a tu turno" if juego.utilidad_terminal(estado) is None else "ver el estado final"
            input(f"\nPulsa Enter para {siguiente}... ")
    final = juego.utilidad_terminal(estado)
    encabezado("FIN DE LA PARTIDA")
    print({1: "Gana el PNJ.", -1: "Gana la persona.", 0: "Empate."}[final])
    print()
    mostrar_estado(juego, estado)


def formato(valor: Fraction) -> str:
    return str(valor) if valor.denominator == 1 else f"{valor} ({float(valor):.4f})"

