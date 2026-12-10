"""Punto de entrada de la partida interactiva."""
from interfaz import jugar_consola
from juego import CriptaNigromante, EmboscadaPuente


def main() -> None:
    print("Proyecto minimax con decisiones aleatorias")
    while True:
        opcion = input("Escenario (1=Cripta, 2=Puente): ").strip()
        if opcion in ("1", "2"):
            break
        print("Escriba 1 o 2.")
    while True:
        try:
            semilla = int(input("Semilla de dados (entero): "))
            break
        except ValueError:
            print("La semilla debe ser un entero.")
    juego = CriptaNigromante() if opcion == "1" else EmboscadaPuente()
    jugar_consola(juego, semilla)


if __name__ == "__main__":
    main()
