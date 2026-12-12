# Entrada de la partida interactiva.
from interfaz import encabezado, jugar_consola
from juego import CriptaNigromante, EmboscadaPuente


def main() -> None:
    encabezado("MINIMAX CON DECISIONES ALEATORIAS")
    print("  1. La cripta del nigromante")
    print("     Duelo entre el paladín y el nigromante.")
    print("  2. Emboscada en el puente")
    print("     Llega a la columna 5 o derrota al goblin.")
    print()
    while True:
        opcion = input("Elige un escenario [1-2]: ").strip()
        if opcion in ("1", "2"):
            break
        print("Escriba 1 o 2.")
    print("\nLa semilla permite repetir las tiradas de la partida.")
    while True:
        try:
            semilla = int(input("Escribe una semilla entera: "))
            break
        except ValueError:
            print("La semilla debe ser un entero.")
    juego = CriptaNigromante() if opcion == "1" else EmboscadaPuente()
    jugar_consola(juego, semilla)


if __name__ == "__main__":
    main()
