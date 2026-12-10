"""Lógica de los escenarios elegidos: Cripta (1) y Puente (2).

Los estados son tuplas inmutables para poder memorizarlos en la búsqueda.
Cada desenlace contiene una probabilidad exacta (Fraction), nunca una estimación.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from fractions import Fraction
from typing import Iterable

Probabilidad = Fraction
Desenlace = tuple[Probabilidad, tuple, str]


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

    def juega_pnj(self, estado: tuple) -> bool:
        return estado[0] % 2 == 1


def _dado(caras: int) -> Iterable[tuple[Fraction, int]]:
    for valor in range(1, caras + 1):
        yield Fraction(1, caras), valor


class CriptaNigromante(Juego):
    """Opción 1. Estado: turno, PV paladín, PV nigromante, escudos y usos."""

    nombre = "Opción 1 - La cripta del nigromante"
    ORDEN_PERSONA = ["Espada", "Golpe sagrado", "Escudo", "Poción"]
    ORDEN_PNJ = ["Rayo", "Maldición", "Escudo", "Drenar vida"]

    def inicial(self) -> tuple:
        return (0, 12, 11, False, False, True, True)

    def utilidad_terminal(self, e: tuple) -> int | None:
        _, paladin, nigromante, *_ = e
        if paladin <= 0:
            return 1
        if nigromante <= 0:
            return -1
        if e[0] >= 6:
            return (nigromante > paladin) - (nigromante < paladin)
        return None

    def acciones_legales(self, e: tuple) -> list[str]:
        if self.utilidad_terminal(e) is not None:
            return []
        _, _, _, esc_p, esc_n, pocion, drenar = e
        if self.juega_pnj(e):
            return [a for a in self.ORDEN_PNJ if not ((a == "Escudo" and esc_n) or (a == "Drenar vida" and not drenar))]
        return [a for a in self.ORDEN_PERSONA if not ((a == "Escudo" and esc_p) or (a == "Poción" and not pocion))]

    @staticmethod
    def _recibir(pv: int, escudo: bool, dano: int) -> tuple[int, bool, int]:
        """Devuelve PV, escudo restante y daño realmente causado."""
        real = max(0, dano - 3) if escudo else dano
        return max(0, pv - real), False if escudo else escudo, real

    def desenlaces(self, e: tuple, accion: str) -> list[Desenlace]:
        t, pal, nig, ep, en, pocion, drenar = e
        siguiente = t + 1
        es_pnj = self.juega_pnj(e)
        if accion == "Escudo":
            return [(Fraction(1), (siguiente, pal, nig, ep if es_pnj else True, True if es_pnj else en, pocion, drenar), "sin dado")]
        if accion in ("Espada", "Rayo"):
            salida = []
            for p, d in _dado(4):
                if es_pnj:
                    nuevo_pal, nuevo_ep, _ = self._recibir(pal, ep, d)
                    estado = (siguiente, nuevo_pal, nig, nuevo_ep, en, pocion, drenar)
                else:
                    nuevo_nig, nuevo_en, _ = self._recibir(nig, en, d)
                    estado = (siguiente, pal, nuevo_nig, ep, nuevo_en, pocion, drenar)
                salida.append((p, estado, f"d4 = {d}"))
            return salida
        if accion in ("Golpe sagrado", "Maldición"):
            salida = []
            # Se agrupan las caras de igual efecto, como permite el enunciado.
            for exito, p, etiqueta in [(False, Fraction(1, 2), "d6 = 1-3 (falla)"), (True, Fraction(1, 2), "d6 = 4-6 (éxito)")]:
                dano = 6 if exito else 0
                if es_pnj:
                    nuevo_pal, nuevo_ep, _ = self._recibir(pal, ep, dano)
                    estado = (siguiente, nuevo_pal, nig, nuevo_ep, en, pocion, drenar)
                else:
                    nuevo_nig, nuevo_en, _ = self._recibir(nig, en, dano)
                    estado = (siguiente, pal, nuevo_nig, ep, nuevo_en, pocion, drenar)
                salida.append((p, estado, etiqueta))
            return salida
        if accion == "Poción":
            return [(p, (siguiente, min(12, pal + d + 2), nig, ep, en, False, drenar), f"d4 + 2 = {d + 2}") for p, d in _dado(4)]
        if accion == "Drenar vida":
            salida = []
            for p, d in _dado(4):
                nuevo_pal, nuevo_ep, dano_real = self._recibir(pal, ep, d)
                salida.append((p, (siguiente, nuevo_pal, min(11, nig + dano_real), nuevo_ep, en, pocion, False), f"d4 = {d}"))
            return salida
        raise ValueError(f"Acción desconocida: {accion}")

    def describir(self, e: tuple) -> str:
        t, pal, nig, ep, en, pocion, drenar = e
        return (f"Turno {t + 1}/6 | Paladín: {pal} PV" + (" (escudo)" if ep else "") +
                f" | Nigromante: {nig} PV" + (" (escudo)" if en else "") +
                f" | poción: {'sí' if pocion else 'no'} | drenar: {'sí' if drenar else 'no'}")


class EmboscadaPuente(Juego):
    """Opción 2. Coordenadas internas cero-indexadas: fila, columna."""

    nombre = "Opción 2 - Emboscada en el puente"
    ORDEN_MOV = [("arriba", -1, 0), ("abajo", 1, 0), ("izquierda", 0, -1), ("derecha", 0, 1)]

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

    @staticmethod
    def _dist(e: tuple) -> int:
        return abs(e[1] - e[3]) + abs(e[2] - e[4])

    def _libre(self, e: tuple, fila: int, col: int, es_pnj: bool) -> bool:
        return 0 <= fila < 3 and 0 <= col < 5 and not (es_pnj and col == 4) and (fila, col) != ((e[1], e[2]) if es_pnj else (e[3], e[4]))

    def acciones_legales(self, e: tuple) -> list[str]:
        if self.utilidad_terminal(e) is not None:
            return []
        es_pnj = self.juega_pnj(e)
        fila, col = (e[3], e[4]) if es_pnj else (e[1], e[2])
        acciones = []
        for nombre, df, dc in self.ORDEN_MOV:
            if self._libre(e, fila + df, col + dc, es_pnj):
                acciones.append(f"Mover {nombre}")
        if not es_pnj and col + 2 < 5 and self._libre(e, fila, col + 1, False) and self._libre(e, fila, col + 2, False):
            acciones.append("Correr")
        distancia = self._dist(e)
        if distancia == 1:
            acciones.append("Atacar de cerca")
        if distancia in (2, 3):
            acciones.append("Disparar")
        acciones.append("Esperar")
        return acciones

    def _cambiar(self, e: tuple, *, ef: int | None = None, ec: int | None = None, gf: int | None = None, gc: int | None = None, pve: int | None = None, pvg: int | None = None) -> tuple:
        t, e_f, e_c, g_f, g_c, pv_e, pv_g = e
        return (t + 1, e_f if ef is None else ef, e_c if ec is None else ec, g_f if gf is None else gf, g_c if gc is None else gc, pv_e if pve is None else pve, pv_g if pvg is None else pvg)

    def desenlaces(self, e: tuple, accion: str) -> list[Desenlace]:
        es_pnj = self.juega_pnj(e)
        if accion.startswith("Mover "):
            direccion = accion[6:]
            df, dc = next((df, dc) for n, df, dc in self.ORDEN_MOV if n == direccion)
            return [(Fraction(1), self._cambiar(e, gf=e[3] + df, gc=e[4] + dc) if es_pnj else self._cambiar(e, ef=e[1] + df, ec=e[2] + dc), "sin dado")]
        if accion == "Esperar":
            return [(Fraction(1), self._cambiar(e), "sin dado")]
        if accion == "Correr":
            # d6=1,2 avanza una; d6=3..6 avanza dos.
            return [(Fraction(1, 3), self._cambiar(e, ec=e[2] + 1), "d6 = 1-2 (avanza 1)"),
                    (Fraction(2, 3), self._cambiar(e, ec=e[2] + 2), "d6 = 3-6 (avanza 2)")]
        if accion == "Atacar de cerca":
            salida = []
            for p, d in _dado(4):
                salida.append((p, self._cambiar(e, pve=max(0, e[5] - d)) if es_pnj else self._cambiar(e, pvg=max(0, e[6] - d)), f"d4 = {d}"))
            return salida
        if accion == "Disparar":
            if es_pnj:
                exito = self._cambiar(e, pve=max(0, e[5] - 2))
            else:
                exito = self._cambiar(e, pvg=max(0, e[6] - 2))
            return [(Fraction(1, 2), self._cambiar(e), "d6 = 1-3 (falla)"), (Fraction(1, 2), exito, "d6 = 4-6 (éxito)")]
        raise ValueError(f"Acción desconocida: {accion}")

    def describir(self, e: tuple) -> str:
        t, ef, ec, gf, gc, pve, pvg = e
        return f"Turno {t + 1}/6 | Exploradora: ({ef + 1}, {ec + 1}), {pve} PV | Goblin: ({gf + 1}, {gc + 1}), {pvg} PV"

