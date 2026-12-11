"""Lógica de los escenarios elegidos: Cripta (1) y Puente (2).

Los estados son tuplas inmutables para poder memorizarlos en la búsqueda.
Cada desenlace contiene una probabilidad exacta (Fraction), nunca una estimación.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from fractions import Fraction
from random import Random
from typing import Iterable

Desenlace = tuple[Fraction, tuple, str]


class Juego(ABC):
    """Contrato común entre la lógica y la IA."""

    nombre: str

    @abstractmethod
    def inicial(self) -> tuple: ...

    @abstractmethod
    def acciones_legales(self, estado: tuple) -> list[str]: ...

    @abstractmethod
    def desenlaces(self, estado: tuple, accion: str) -> list[Desenlace]: ...

    @abstractmethod
    def utilidad_terminal(self, estado: tuple) -> int | None:
        """+1 gana PNJ, -1 gana persona, 0 empate; None si continúa."""

    @abstractmethod
    def describir(self, estado: tuple) -> str: ...

    @abstractmethod
    def puntaje_inmediato(self, estado: tuple) -> Fraction:
        """Puntaje voraz de un estado en juego, estrictamente entre -1 y 1."""

    def juega_pnj(self, estado: tuple) -> bool:
        return estado[0] % 2 == 1


def _dado(caras: int) -> Iterable[tuple[Fraction, int]]:
    probabilidad = Fraction(1, caras)
    for valor in range(1, caras + 1):
        yield probabilidad, valor


def _d6(fallo: tuple, exito: tuple, minimo: int) -> list[Desenlace]:
    salida = []
    for probabilidad, cara in _dado(6):
        if cara < minimo:
            salida.append((probabilidad, fallo, f"d6 = {cara} (falla)"))
        else:
            salida.append((probabilidad, exito, f"d6 = {cara} (éxito)"))
    return salida


def tirar_dado(desenlaces: list[Desenlace], azar: Random) -> tuple[tuple, str]:
    """Las acciones sin dado tienen una rama. Las demás tienen una por cara."""
    _, estado, texto = desenlaces[0] if len(desenlaces) == 1 else azar.choice(desenlaces)
    return estado, texto


class CriptaNigromante(Juego):
    """Opción 1. Estado: turno, PV paladín, PV nigromante, escudos y usos."""

    nombre = "Opción 1 - La cripta del nigromante"

    def inicial(self) -> tuple:
        return (0, 12, 11, False, False, True, True)

    def utilidad_terminal(self, e: tuple) -> int | None:
        turno, paladin, nigromante, *_ = e
        if paladin <= 0:
            return 1
        if nigromante <= 0:
            return -1
        if turno >= 6:
            if nigromante == paladin:
                return 0
            return 1 if nigromante > paladin else -1
        return None

    def puntaje_inmediato(self, estado: tuple) -> Fraction:
        _, vida_paladin, vida_nigromante, *_ = estado
        return Fraction(vida_nigromante - vida_paladin, 12)

    def acciones_legales(self, e: tuple) -> list[str]:
        if self.utilidad_terminal(e) is not None:
            return []
        _, _, _, esc_p, esc_n, pocion, drenar = e
        if self.juega_pnj(e):
            acciones = ["Rayo", "Maldición"]
            escudo, disponible, recurso = esc_n, drenar, "Drenar vida"
        else:
            acciones = ["Espada", "Golpe sagrado"]
            escudo, disponible, recurso = esc_p, pocion, "Poción"
        if not escudo:
            acciones.append("Escudo")
        if disponible:
            acciones.append(recurso)
        return acciones

    @staticmethod
    def _recibir(pv: int, escudo: bool, dano: int) -> int:
        """Calcula los PV restantes después de un golpe que acertó."""
        real = max(0, dano - 3) if escudo else dano
        return max(0, pv - real)

    def _golpear(self, e: tuple, dano: int) -> tuple:
        turno, pal, nig, ep, en, pocion, drenar = e
        if self.juega_pnj(e):
            return (turno + 1, self._recibir(pal, ep, dano), nig, False, en, pocion, drenar)
        return (turno + 1, pal, self._recibir(nig, en, dano), ep, False, pocion, drenar)

    def desenlaces(self, e: tuple, accion: str) -> list[Desenlace]:
        t, pal, nig, ep, en, pocion, drenar = e
        siguiente = t + 1
        if accion == "Escudo":
            es_pnj = self.juega_pnj(e)
            estado = (siguiente, pal, nig, ep or not es_pnj, en or es_pnj, pocion, drenar)
            return [(Fraction(1), estado, "sin dado")]
        if accion in ("Espada", "Rayo"):
            return [(p, self._golpear(e, cara), f"d4 = {cara}") for p, cara in _dado(4)]
        if accion in ("Golpe sagrado", "Maldición"):
            fallo = (siguiente, *e[1:])
            return _d6(fallo, self._golpear(e, 6), 4)
        if accion == "Poción":
            return [
                (p, (siguiente, min(12, pal + cara + 2), nig, ep, en, False, drenar),
                 f"d4 = {cara} (cura {cara + 2} antes del límite)")
                for p, cara in _dado(4)
            ]
        if accion == "Drenar vida":
            salida = []
            for p, cara in _dado(4):
                nuevo_pal = self._recibir(pal, ep, cara)
                dano_real = pal - nuevo_pal
                estado = (siguiente, nuevo_pal, min(11, nig + dano_real), False, en, pocion, False)
                salida.append((p, estado, f"d4 = {cara}"))
            return salida
        raise ValueError(f"Acción desconocida: {accion}")

    def describir(self, e: tuple) -> str:
        _, pal, nig, ep, en, pocion, drenar = e
        return (f"Paladín: {pal} PV" + (" (escudo)" if ep else "") +
                f" | Nigromante: {nig} PV" + (" (escudo)" if en else "") +
                f" | poción: {'sí' if pocion else 'no'} | drenar: {'sí' if drenar else 'no'}")


class EmboscadaPuente(Juego):
    """Opción 2. Coordenadas internas cero-indexadas: fila, columna."""

    nombre = "Opción 2 - Emboscada en el puente"
    MOVIMIENTOS = {
        "Mover arriba": (-1, 0),
        "Mover abajo": (1, 0),
        "Mover izquierda": (0, -1),
        "Mover derecha": (0, 1),
    }

    def inicial(self) -> tuple:
        return (0, 1, 0, 1, 3, 7, 4)  # turno, E fila/col, G fila/col, PV E/G

    def utilidad_terminal(self, e: tuple) -> int | None:
        t, _, ec, _, _, pv_e, pv_g = e
        if pv_e <= 0:
            return 1
        if pv_g <= 0:
            return -1
        if ec == 4:
            return -1
        if t >= 6:
            return 1
        return None

    def puntaje_inmediato(self, estado: tuple) -> Fraction:
        _, _, columna_exploradora, _, _, vida_exploradora, vida_goblin = estado
        distancia_salida = 4 - columna_exploradora
        return Fraction(3 * distancia_salida + vida_goblin - vida_exploradora, 16)

    @staticmethod
    def _dist(e: tuple) -> int:
        return abs(e[1] - e[3]) + abs(e[2] - e[4])

    def _libre(self, e: tuple, fila: int, col: int, es_pnj: bool) -> bool:
        rival = (e[1], e[2]) if es_pnj else (e[3], e[4])
        limite_columna = 4 if es_pnj else 5
        return 0 <= fila < 3 and 0 <= col < limite_columna and (fila, col) != rival

    def acciones_legales(self, e: tuple) -> list[str]:
        if self.utilidad_terminal(e) is not None:
            return []
        es_pnj = self.juega_pnj(e)
        fila, col = (e[3], e[4]) if es_pnj else (e[1], e[2])
        acciones = []
        for movimiento, (df, dc) in self.MOVIMIENTOS.items():
            if self._libre(e, fila + df, col + dc, es_pnj):
                acciones.append(movimiento)
        if not es_pnj and self._libre(e, fila, col + 1, False) and self._libre(e, fila, col + 2, False):
            acciones.append("Correr")
        distancia = self._dist(e)
        if distancia == 1:
            acciones.append("Atacar de cerca")
        if distancia in (2, 3):
            acciones.append("Disparar")
        acciones.append("Esperar")
        return acciones

    def _cambiar(
        self, e: tuple, *, ef: int | None = None, ec: int | None = None,
        gf: int | None = None, gc: int | None = None,
        pve: int | None = None, pvg: int | None = None,
    ) -> tuple:
        t, e_f, e_c, g_f, g_c, pv_e, pv_g = e
        return (
            t + 1,
            e_f if ef is None else ef,
            e_c if ec is None else ec,
            g_f if gf is None else gf,
            g_c if gc is None else gc,
            pv_e if pve is None else pve,
            pv_g if pvg is None else pvg,
        )

    def _golpear(self, e: tuple, dano: int) -> tuple:
        if self.juega_pnj(e):
            return self._cambiar(e, pve=max(0, e[5] - dano))
        return self._cambiar(e, pvg=max(0, e[6] - dano))

    def desenlaces(self, e: tuple, accion: str) -> list[Desenlace]:
        if accion in self.MOVIMIENTOS:
            df, dc = self.MOVIMIENTOS[accion]
            if self.juega_pnj(e):
                estado = self._cambiar(e, gf=e[3] + df, gc=e[4] + dc)
            else:
                estado = self._cambiar(e, ef=e[1] + df, ec=e[2] + dc)
            return [(Fraction(1), estado, "sin dado")]
        if accion == "Esperar":
            return [(Fraction(1), self._cambiar(e), "sin dado")]
        if accion == "Correr":
            avanza_una = self._cambiar(e, ec=e[2] + 1)
            avanza_dos = self._cambiar(e, ec=e[2] + 2)
            return _d6(avanza_una, avanza_dos, 3)
        if accion == "Atacar de cerca":
            return [(p, self._golpear(e, cara), f"d4 = {cara}") for p, cara in _dado(4)]
        if accion == "Disparar":
            return _d6(self._cambiar(e), self._golpear(e, 2), 4)
        raise ValueError(f"Acción desconocida: {accion}")

    def describir(self, e: tuple) -> str:
        _, ef, ec, gf, gc, pve, pvg = e
        return f"Exploradora: ({ef + 1}, {ec + 1}), {pve} PV | Goblin: ({gf + 1}, {gc + 1}), {pvg} PV"

