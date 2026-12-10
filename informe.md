# Informe - Minimax con decisiones aleatorias

## Opciones elegidas

Se implementaron dos escenarios: **Opción 1: La cripta del nigromante** y **Opción 2: Emboscada en el puente**. El programa está separado en lógica (`juego.py`), IA (`ia.py`) e interfaz de consola (`interfaz.py`).

## Representación del estado

Los estados son tuplas inmutables. Esto permite usarlos como claves de la memoización sin cambiar las reglas ni cortar la búsqueda.

| Escenario | Estado |
|---|---|
| Cripta | `(turno, PV_paladín, PV_nigromante, escudo_paladín, escudo_nigromante, poción_disponible, drenar_disponible)` |
| Puente | `(turno, fila_exploradora, columna_exploradora, fila_goblin, columna_goblin, PV_exploradora, PV_goblin)` |

`turno` es la cantidad de acciones ya ejecutadas. La persona juega cuando es par y el PNJ cuando es impar. Un estado terminal vale +1 si gana el PNJ, -1 si gana la persona y 0 si hay empate. Se recorren todos los turnos restantes, hasta un terminal o el sexto turno.

## Nodos de azar y probabilidades

No se lanzan dados para valorar el árbol. Cada acción genera ramas con `Fraction`, por lo que las probabilidades son exactas:

| Regla | Ramas usadas en el árbol |
|---|---|
| d4 | 1, 2, 3 y 4, cada una con 1/4 |
| d6: 4 o más | falla con 1/2 y éxito con 1/2 |
| Correr en el puente (d6: 3 o más) | avanza 1 con 1/3; avanza 2 con 2/3 |
| Disparar (d6: 4 o más) | falla con 1/2 y acierta con 1/2 |
| Acciones sin dado | una rama con probabilidad 1 |

En cada nodo del PNJ se toma el máximo; en cada nodo de la persona, el mínimo; y cada nodo de azar es la suma ponderada de sus ramas. El desempate conserva la primera acción en el orden de las tablas del enunciado.

## Árbol de los dos últimos turnos de una partida real

Escenario: Cripta. Persona y PNJ juegan minimax. Semilla de dados: 2. Al inicio del turno 5 el estado fue: paladín 7 PV, nigromante 9 PV, sin escudos, poción disponible para el paladín y Drenar vida ya usado.

```text
Turno 5, MIN (paladín): Poción
|- d4+2 = 3, prob. 1/4 -> paladín 10, nigromante 9
|- d4+2 = 4, prob. 1/4 -> paladín 11, nigromante 9
|- d4+2 = 5, prob. 1/4 -> paladín 12, nigromante 9  [ocurrió]
`- d4+2 = 6, prob. 1/4 -> paladín 12, nigromante 9

Turno 6 del resultado ocurrido, MAX (nigromante):
|- Rayo: 1/4*(-1) + 1/4*(-1) + 1/4*(0) + 1/4*(+1) = -1/4
|  |- d4=1 -> 11 contra 9: -1
|  |- d4=2 -> 10 contra 9: -1
|  |- d4=3 ->  9 contra 9:  0
|  `- d4=4 ->  8 contra 9: +1
|- Maldición: 1/2*(-1) + 1/2*(+1) = 0  [elegida]
|  |- falla (d6=1..3) -> 12 contra 9: -1
|  `- éxito (d6=4..6) -> 6 contra 9: +1  [ocurrió]
`- Escudo: sin dado -> 12 contra 9: -1
```

El valor máximo es 0, por eso el PNJ escoge Maldición. El dado de la partida cayó en el grupo de éxito y ganó el nigromante. Este ejemplo muestra que la decisión se toma por valor esperado de ganar, no por daño promedio solamente.

## Experimento 1: valor del estado inicial

Los valores se ven desde el punto de vista del PNJ.

| Escenario | Valor inicial | Valores de la primera acción de la persona | Mejor decisión de la persona | Ventaja |
|---|---:|---|---|---|
| Cripta | 27/1024 = 0.0264 | Espada: 109/1024; Golpe sagrado: 27/1024; Escudo: 19/64; Poción: 67/128 | Golpe sagrado (el mínimo) | PNJ, leve |
| Puente | -19/576 = -0.0330 | Mover arriba: 2/3; Mover abajo: 2/3; Mover derecha: 1/2; Correr: -19/576; Disparar: 2/9; Esperar: 2/3 | Correr (el mínimo) | Persona, leve |

## Experimento 2: minimax contra minimax

Se jugaron 10 000 partidas por escenario, con semilla 51. La persona eligió el menor valor y el PNJ el mayor en cada estado; los dados sí se lanzaron solo para simular las partidas.

| Escenario | PNJ gana | Empates | Persona gana | Promedio observado | Valor inicial exacto |
|---|---:|---:|---:|---:|---:|
| Cripta | 4 764 | 648 | 4 588 | 0.0176 | 0.0264 |
| Puente | 4 792 | 0 | 5 208 | -0.0416 | -0.0330 |

Los promedios están cerca de los valores iniciales. La diferencia es la variabilidad natural de una muestra finita de dados.

## Experimento 3: PNJ contra personas simuladas

Cada celda reporta `victorias del PNJ / empates / derrotas del PNJ`, en 1 000 partidas. Semilla base: 51.

### Cripta

| Persona | PNJ minimax | PNJ voraz | PNJ al azar |
|---|---|---|---|
| Al azar | 729 / 73 / 198 | 713 / 65 / 222 | 434 / 99 / 467 |
| Voraz | 500 / 62 / 438 | 491 / 66 / 443 | 238 / 60 / 702 |

### Puente

| Persona | PNJ minimax | PNJ voraz | PNJ al azar |
|---|---|---|
| Al azar | 979 / 0 / 21 | 965 / 0 / 35 | 944 / 0 / 56 |
| Voraz | 564 / 0 / 436 | 417 / 0 / 583 | 318 / 0 / 682 |

## Conclusiones

El PNJ minimax obtiene el mejor resultado frente a las dos personas simuladas en ambos escenarios. La diferencia frente al PNJ voraz es pequeña contra una persona al azar, porque allí muchos errores no se castigan; aumenta frente a la persona voraz, especialmente en el puente, donde planear movimientos y la condición de salida tiene más importancia que el efecto inmediato. El PNJ al azar es claramente el más débil contra la persona voraz. Los resultados de minimax contra minimax concuerdan con el signo del valor inicial: ligera ventaja del PNJ en la cripta y ligera ventaja de la persona en el puente.
