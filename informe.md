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

Cada cara tiene su propia rama con probabilidad exacta (`Fraction`). En el cálculo a mano se pueden agrupar las caras que dejan el mismo estado. El sorteo se hace al ejecutar una acción en la consola o en una simulación.

| Regla | Ramas usadas en el árbol |
|---|---|
| d4 | 1, 2, 3 y 4, cada una con 1/4 |
| Golpe sagrado y Maldición (d6: 4 o más) | falla con 1/2 y acierta con 1/2 |
| Correr en el puente (d6: 3 o más) | avanza 1 con 1/3; avanza 2 con 2/3 |
| Disparar (d6: 4 o más) | falla con 1/2 y acierta con 1/2 |
| Acciones sin dado | una rama con probabilidad 1 |

En cada nodo del PNJ se toma el máximo. En cada nodo de la persona se toma el mínimo. En un nodo de azar se suman los valores de las ramas, cada uno multiplicado por su probabilidad. El desempate conserva la primera acción en el orden de las tablas del enunciado. La caché guarda el valor de los estados ya calculados para reutilizarlo si aparecen en otra rama.

## Árbol de los dos últimos turnos: Cripta

En la Cripta, con semilla `315`, la persona elige Golpe sagrado, Golpe sagrado y Poción (opciones `2, 2, 4`). El PNJ usa Drenar vida y Rayo en sus primeros turnos. Al empezar el turno 5, el paladín tiene 7 PV, el nigromante 9 PV, nadie tiene escudo, la Poción está disponible y Drenar vida ya se usó.

### Turno 5 (MIN)

Cada par indica los PV del paladín y del nigromante en el estado que recibe MAX. Los estados sin asterisco tienen ambos escudos inactivos.

| Acción | Ramas hacia el turno 6 | Cálculo del valor esperado |
|---|---|---:|
| Espada | d4 = 1, 2, 3 o 4 → (7, 8), (7, 7), (7, 6) o (7, 5), respectivamente | (1 + 1 + 3/4 + 1/4) / 4 = 3/4 |
| Golpe sagrado | d6 = 1–3 → (7, 9), d6 = 4–6 → (7, 3) | (1 + 0) / 2 = 1/2 |
| Escudo | Sin dado → (7, 9)*, con escudo activo para el paladín | 1 |
| Poción | d4 = 1 → (10, 9), d4 = 2 → (11, 9), d4 = 3 o 4 → (12, 9) | (3/4 + 1/4 + 0 + 0) / 4 = 1/4 |

El mínimo es `1/4`, así que el paladín escoge Poción. En la partida salió **d4 = 3**, que cura 5 PV y lo deja en (12, 9).

### Turno 6 (MAX)

Cada lista muestra las utilidades terminales y la media a su derecha. Para Rayo se usan las cuatro caras en orden, cada una con probabilidad `1/4`. Para Maldición se usan fallo y acierto, cada uno con probabilidad `1/2`. Escudo tiene un único resultado.

| PV al empezar MAX | Rayo | Maldición | Escudo | Máximo |
|---|---|---|---:|---:|
| (7, 8) | (1, 1, 1, 1) → 1 | (1, 1) → 1 | 1 | 1 |
| (7, 7) | (1, 1, 1, 1) → 1 | (0, 1) → 1/2 | 0 | 1 |
| (7, 6) | (0, 1, 1, 1) → 3/4 | (−1, 1) → 0 | −1 | 3/4 |
| (7, 5) | (−1, 0, 1, 1) → 1/4 | (−1, 1) → 0 | −1 | 1/4 |
| (7, 9) | (1, 1, 1, 1) → 1 | (1, 1) → 1 | 1 | 1 |
| (7, 3) | (−1, −1, −1, 0) → −3/4 | (−1, 1) → 0 | −1 | 0 |
| (7, 9)\* | (1, 1, 1, 1) → 1 | (1, 1) → 1 | 1 | 1 |
| (10, 9) | (0, 1, 1, 1) → 3/4 | (−1, 1) → 0 | −1 | 3/4 |
| (11, 9) | (−1, 0, 1, 1) → 1/4 | (−1, 1) → 0 | −1 | 1/4 |
| **(12, 9)** | (−1, −1, 0, 1) → −1/4 | (−1, 1) → 0 | −1 | **0** |

En (12, 9), Rayo deja al paladín en 11, 10, 9 u 8 PV. Maldición lo deja en 12 si falla y en 6 si acierta, así que su valor es `(−1 + 1) / 2 = 0`. Escudo deja los PV en 12 contra 9. El PNJ escoge Maldición por tener el valor más alto. Salió **d6 = 5** y ganó el nigromante con 9 PV contra 6.

### Árbol dibujado de la Cripta

El siguiente diagrama muestra el turno 5 y todas sus ramas hasta los nodos MAX del turno 6. Los valores indicados en cada nodo MAX se calculan en los subárboles que aparecen después.

```mermaid
flowchart TD
    MIN["MIN: paladín, turno 5<br/>7 PV contra 9 PV<br/>Valor = 1/4"]
    MIN -->|Espada: 3/4| ESP{"AZAR: dado de 4 caras"}
    MIN -->|Golpe sagrado: 1/2| GOL{"AZAR: dado de 6 caras"}
    MIN -->|Escudo: 1| G["MAX G: 7 contra 9<br/>con escudo<br/>Valor = 1"]
    MIN -->|Poción: 1/4| POC{"AZAR: dado de 4 caras"}
    ESP -->|"1: 1/4"| A["MAX A: 7 contra 8<br/>Valor = 1"]
    ESP -->|"2: 1/4"| B["MAX B: 7 contra 7<br/>Valor = 1"]
    ESP -->|"3: 1/4"| C["MAX C: 7 contra 6<br/>Valor = 3/4"]
    ESP -->|"4: 1/4"| D["MAX D: 7 contra 5<br/>Valor = 1/4"]
    GOL -->|"1 a 3: 1/2"| E["MAX E: 7 contra 9<br/>Valor = 1"]
    GOL -->|"4 a 6: 1/2"| F["MAX F: 7 contra 3<br/>Valor = 0"]
    POC -->|"1: 1/4"| H["MAX H: 10 contra 9<br/>Valor = 3/4"]
    POC -->|"2: 1/4"| I["MAX I: 11 contra 9<br/>Valor = 1/4"]
    POC -->|"3: 1/4, ocurrió"| J["MAX J: 12 contra 9<br/>Valor = 0"]
    POC -->|"4: 1/4"| J
```

En la partida se llegó al nodo **MAX J**. Este es el desarrollo visual de sus acciones y de los resultados de los dados:

```mermaid
flowchart TD
    J["MAX J: nigromante, turno 6<br/>Paladín 12 PV, nigromante 9 PV<br/>Valor = 0"]
    J -->|"Rayo: -1/4"| R{"AZAR: dado de 4 caras"}
    J -->|"Maldición: 0, elegida"| M{"AZAR: dado de 6 caras"}
    J -->|"Escudo: -1"| S["Terminal: 12 contra 9<br/>Utilidad = -1"]
    R -->|"1: 1/4"| R1["11 contra 9<br/>Utilidad = -1"]
    R -->|"2: 1/4"| R2["10 contra 9<br/>Utilidad = -1"]
    R -->|"3: 1/4"| R3["9 contra 9<br/>Utilidad = 0"]
    R -->|"4: 1/4"| R4["8 contra 9<br/>Utilidad = +1"]
    M -->|"1 a 3: 1/2"| M1["Falla: 12 contra 9<br/>Utilidad = -1"]
    M -->|"4 a 6: 1/2"| M2["Acierta: 6 contra 9<br/>Utilidad = +1"]
```

Rayo vale `(-1 - 1 + 0 + 1) / 4 = -1/4`; Maldición vale `(-1 + 1) / 2 = 0`; Escudo vale `-1`. MAX elige Maldición porque `0` es el mayor valor.

Los pares indican `(PV del paladín, PV del nigromante)`. Cada letra `A` a `J` representa un nodo MAX del turno 6, desarrollado debajo del árbol para evitar repetir ramas. El asterisco indica que el escudo del paladín está activo.

```text
MIN turno 5: (7, 9), sin escudos                         valor = 1/4
|
|-- Espada -> AZAR d4
|   |-- 1 (1/4) -> MAX A: (7, 8), valor 1
|   |-- 2 (1/4) -> MAX B: (7, 7), valor 1
|   |-- 3 (1/4) -> MAX C: (7, 6), valor 3/4
|   `-- 4 (1/4) -> MAX D: (7, 5), valor 1/4
|   Valor: (1 + 1 + 3/4 + 1/4) / 4 = 3/4
|
|-- Golpe sagrado -> AZAR d6
|   |-- 1 a 3 (1/2) -> MAX E: (7, 9), valor 1
|   `-- 4 a 6 (1/2) -> MAX F: (7, 3), valor 0
|   Valor: (1 + 0) / 2 = 1/2
|
|-- Escudo -> sin dado -> MAX G: (7, 9)*, valor 1
|
`-- Poción -> AZAR d4
    |-- 1 (1/4) -> MAX H: (10, 9), valor 3/4
    |-- 2 (1/4) -> MAX I: (11, 9), valor 1/4
    |-- 3 (1/4) -> MAX J: (12, 9), valor 0 [ocurrió]
    `-- 4 (1/4) -> MAX J: (12, 9), valor 0
    Valor: (3/4 + 1/4 + 0 + 0) / 4 = 1/4
```

Cada nodo MAX tiene las mismas tres acciones legales: Rayo, Maldición y Escudo. En los subárboles siguientes, los números entre corchetes son las **utilidades terminales** de cada rama de azar, en orden; `R` representa el d4 de Rayo, `M` representa fallo/acierto de Maldición y `E` representa Escudo sin dado. Para `R`, cada utilidad tiene probabilidad `1/4`; para `M`, cada una tiene probabilidad `1/2`. Drenar vida no aparece porque ya se había usado.

```text
MAX A (7, 8)
|-- R -> AZAR [ 1,  1,  1, 1] -> (1+1+1+1)/4 = 1
|-- M -> AZAR [ 1,  1]         -> (1+1)/2 = 1
`-- E -> terminal 1                               MAX = 1

MAX B (7, 7)
|-- R -> AZAR [ 1,  1,  1, 1] -> 1
|-- M -> AZAR [ 0,  1]         -> 1/2
`-- E -> terminal 0                               MAX = 1

MAX C (7, 6)
|-- R -> AZAR [ 0,  1,  1, 1] -> 3/4
|-- M -> AZAR [-1,  1]         -> 0
`-- E -> terminal -1                              MAX = 3/4

MAX D (7, 5)
|-- R -> AZAR [-1,  0,  1, 1] -> 1/4
|-- M -> AZAR [-1,  1]         -> 0
`-- E -> terminal -1                              MAX = 1/4

MAX E (7, 9) y MAX G (7, 9 con escudo del paladín)
|-- R -> AZAR [ 1,  1,  1, 1] -> 1
|-- M -> AZAR [ 1,  1]         -> 1
`-- E -> terminal 1                               MAX = 1

MAX F (7, 3)
|-- R -> AZAR [-1, -1, -1, 0] -> -3/4
|-- M -> AZAR [-1,  1]         -> 0
`-- E -> terminal -1                              MAX = 0

MAX H (10, 9)
|-- R -> AZAR [ 0,  1,  1, 1] -> 3/4
|-- M -> AZAR [-1,  1]         -> 0
`-- E -> terminal -1                              MAX = 3/4

MAX I (11, 9)
|-- R -> AZAR [-1,  0,  1, 1] -> 1/4
|-- M -> AZAR [-1,  1]         -> 0
`-- E -> terminal -1                              MAX = 1/4

MAX J (12, 9) [ocurrió]
|-- R -> AZAR [-1, -1,  0, 1] -> -1/4
|-- M -> AZAR [-1,  1]         -> 0 [elegida; salió 5]
`-- E -> terminal -1                              MAX = 0
```

## Árbol de los dos últimos turnos: Puente

Esta partida se puede reproducir seleccionando el Puente, con semilla `1` y las acciones `4, 4, 4` en los turnos de la persona. Primero la exploradora corrió, el goblin disparó, ella se movió a la derecha y el goblin atacó de cerca. Al comenzar el turno 5, la exploradora está en `(fila 2, columna 3)` con 4 PV y el goblin en `(fila 2, columna 4)` con 4 PV. Son adyacentes y la columna 5 es la salida.

Los valores son desde el punto de vista del goblin: `+1` si gana y `−1` si gana la exploradora. En este escenario no hay empates.

### Turno 5: MIN (exploradora)

| Acción | Ramas y cálculo | Valor |
|---|---|---:|
| Mover arriba | Sin dado: llega a `(1, 3)` y pasa al turno 6. El máximo del goblin es `+1`. | 1 |
| Mover abajo | Sin dado: llega a `(3, 3)` y pasa al turno 6. El máximo del goblin es `+1`. | 1 |
| Mover izquierda | Sin dado: llega a `(2, 2)` y pasa al turno 6. El máximo del goblin es `+1`. | 1 |
| Atacar de cerca | Cada cara del d4 tiene probabilidad `1/4`. Con 1, 2 o 3 el goblin sobrevive y su máximo es `+1`; con 4 queda en 0 PV y gana inmediatamente la exploradora (`−1`). | `(1 + 1 + 1 − 1) / 4 = 1/2` |
| Esperar | Sin dado: ambos permanecen en sus casillas y el máximo del goblin en el turno 6 es `+1`. | 1 |

No puede moverse a la derecha ni correr porque el goblin ocupa la casilla `(2, 4)`. Tampoco puede disparar porque la distancia entre ambos es 1. El mínimo es `1/2`, por lo que la exploradora escoge **Atacar de cerca**. En la partida salió **d4 = 3**: el goblin quedó con 1 PV y se pasó al turno 6.

### Turno 6: MAX (goblin)

Las siguientes ramas muestran el cálculo de MAX para todos los estados no terminales que puede dejar el turno 5. En cada uno, la exploradora conserva 4 PV y ya no tiene más turnos; por eso, si sigue viva al finalizar el turno 6 sin haber cruzado, gana el goblin.

| Estado al empezar MAX | Acciones legales del goblin y sus valores | Máximo |
|---|---|---:|
| Exploradora en `(1, 3)`, goblin en `(2, 4)` con 4 PV | Mover arriba, mover abajo, mover izquierda, disparar y esperar: todas valen `+1`. | 1 |
| Exploradora en `(3, 3)`, goblin en `(2, 4)` con 4 PV | Mover arriba, mover abajo, mover izquierda, disparar y esperar: todas valen `+1`. | 1 |
| Exploradora en `(2, 2)`, goblin en `(2, 4)` con 4 PV | Mover arriba, mover abajo, mover izquierda, disparar y esperar: todas valen `+1`. | 1 |
| Exploradora en `(2, 3)`, goblin en `(2, 4)` con 1, 2, 3 o 4 PV | Mover arriba, mover abajo, atacar de cerca y esperar: todas valen `+1`. Los valores de 1, 2 y 3 PV vienen del ataque; 4 PV corresponde a esperar. | 1 |

En las filas donde puede disparar, tanto el fallo como el acierto valen `+1`: el disparo hace como máximo 2 de daño y la exploradora parte de 4 PV. En la última fila, las cuatro caras del ataque de cerca también valen `+1`: si sale 4 la deja en 0 PV y, con cualquier otra cara, gana al terminar el sexto turno. En la partida real todas las acciones empataron, así que el goblin eligió **Mover arriba**, la primera según el orden de acciones, y ganó por el límite de turnos.

### Árbol dibujado del Puente

El diagrama muestra todas las acciones legales de la exploradora en el turno 5. Los nodos MAX A a D representan las respuestas del goblin en el turno 6; sus acciones y cálculos aparecen debajo.

```mermaid
flowchart TD
    MIN["MIN: exploradora, turno 5<br/>E en 2,3 con 4 PV<br/>G en 2,4 con 4 PV<br/>Valor = 1/2"]
    MIN -->|"Mover arriba: 1"| A["MAX A: E en 1,3<br/>G con 4 PV<br/>Valor = 1"]
    MIN -->|"Mover abajo: 1"| B["MAX B: E en 3,3<br/>G con 4 PV<br/>Valor = 1"]
    MIN -->|"Mover izquierda: 1"| C["MAX C: E en 2,2<br/>G con 4 PV<br/>Valor = 1"]
    MIN -->|"Atacar de cerca: 1/2"| DADO{"AZAR: dado de 4 caras"}
    MIN -->|"Esperar: 1"| D4["MAX D: E en 2,3<br/>G con 4 PV<br/>Valor = 1"]
    DADO -->|"1: 1/4"| D3["MAX D: G con 3 PV<br/>Valor = 1"]
    DADO -->|"2: 1/4"| D2["MAX D: G con 2 PV<br/>Valor = 1"]
    DADO -->|"3: 1/4, ocurrió"| D1["MAX D: G con 1 PV<br/>Valor = 1"]
    DADO -->|"4: 1/4"| WIN["Goblin con 0 PV<br/>Gana exploradora<br/>Utilidad = -1"]
```

La rama que ocurrió en la partida llega al **MAX D** con el goblin en 1 PV. Este es el último turno:

```mermaid
flowchart TD
    D["MAX D: goblin, turno 6<br/>E con 4 PV; G con 1 PV<br/>Valor = 1"]
    D -->|"Mover arriba: 1, elegida"| UP["Sin dado<br/>Fin de turnos: utilidad +1"]
    D -->|"Mover abajo: 1"| DOWN["Sin dado<br/>Fin de turnos: utilidad +1"]
    D -->|"Atacar de cerca: 1"| AT{"AZAR: dado de 4 caras"}
    D -->|"Esperar: 1"| WAIT["Sin dado<br/>Fin de turnos: utilidad +1"]
    AT -->|"1: 1/4"| A1["E queda con 3 PV<br/>Fin de turnos: utilidad +1"]
    AT -->|"2: 1/4"| A2["E queda con 2 PV<br/>Fin de turnos: utilidad +1"]
    AT -->|"3: 1/4"| A3["E queda con 1 PV<br/>Fin de turnos: utilidad +1"]
    AT -->|"4: 1/4"| A4["E queda con 0 PV<br/>Gana goblin: utilidad +1"]
```

El ataque del turno 5 vale `(1 + 1 + 1 - 1) / 4 = 1/2`; las demás acciones de MIN valen `1`, así que escoge atacar. En el turno 6, el ataque del goblin vale `(1 + 1 + 1 + 1) / 4 = 1`. Todas sus acciones empatan con valor `1`, por lo que elige la primera: mover arriba.

`E` y `G` indican la posición `(fila, columna)` de la exploradora y el goblin. Los nodos MAX se desarrollan debajo; `U` es la utilidad terminal desde la perspectiva del goblin.

```text
MIN turno 5: E=(2,3), 4 PV; G=(2,4), 4 PV              valor = 1/2
|
|-- Mover arriba    -> sin dado -> MAX A: E=(1,3), G 4 PV -> 1
|-- Mover abajo     -> sin dado -> MAX B: E=(3,3), G 4 PV -> 1
|-- Mover izquierda -> sin dado -> MAX C: E=(2,2), G 4 PV -> 1
|
|-- Atacar de cerca -> AZAR d4
|   |-- 1 (1/4) -> MAX D: E=(2,3), G 3 PV -> 1
|   |-- 2 (1/4) -> MAX D: E=(2,3), G 2 PV -> 1
|   |-- 3 (1/4) -> MAX D: E=(2,3), G 1 PV -> 1 [ocurrió]
|   `-- 4 (1/4) -> G queda en 0 PV -> terminal U = -1
|   Valor: (1 + 1 + 1 - 1) / 4 = 1/2
|
`-- Esperar -> sin dado -> MAX D: E=(2,3), G 4 PV -> 1
```

En los nodos A, B y C, las acciones legales y los valores del goblin son iguales, aunque la posición de la exploradora sea diferente. En D también se agrupan las ramas con 1, 2, 3 o 4 PV del goblin porque tienen las mismas acciones y utilidades finales.

```text
MAX A, B y C -> goblin en (2,4), exploradora con 4 PV
|-- Mover arriba    -> sin dado -> terminal U = 1
|-- Mover abajo     -> sin dado -> terminal U = 1
|-- Mover izquierda -> sin dado -> terminal U = 1
|-- Disparar -> AZAR d6
|   |-- 1 a 3 (1/2): falla   -> terminal U = 1
|   `-- 4 a 6 (1/2): acierta -> terminal U = 1
|   Valor: (1 + 1) / 2 = 1
`-- Esperar -> sin dado -> terminal U = 1              MAX = 1

MAX D -> E=(2,3), 4 PV; G=(2,4), 1 a 4 PV
|-- Mover arriba -> sin dado -> terminal U = 1 [elegida]
|-- Mover abajo  -> sin dado -> terminal U = 1
|-- Atacar de cerca -> AZAR d4
|   |-- 1 (1/4) -> terminal U = 1
|   |-- 2 (1/4) -> terminal U = 1
|   |-- 3 (1/4) -> terminal U = 1
|   `-- 4 (1/4) -> terminal U = 1
|   Valor: (1 + 1 + 1 + 1) / 4 = 1
`-- Esperar -> sin dado -> terminal U = 1              MAX = 1
```

## Experimento 1: valor del estado inicial

Los valores se ven desde el punto de vista del PNJ.

| Escenario | Valor inicial | Valores de la primera acción de la persona | Mejor decisión de la persona | Ventaja |
|---|---:|---|---|---|
| Cripta | 27/1024 = 0.0264 | Espada (89/1024), Golpe sagrado (27/1024), Escudo (59/512), Poción (67/128) | Golpe sagrado | PNJ, leve |
| Puente | -19/576 = -0.0330 | Mover arriba (2/3), Mover abajo (2/3), Mover derecha (1/2), Correr (-19/576), Disparar (2/9), Esperar (2/3) | Correr | Persona, leve |

## Experimento 2: minimax contra minimax

Se jugaron 10 000 partidas por escenario, con semilla 51. La persona eligió el menor valor y el PNJ el mayor en cada estado; los dados sí se lanzaron solo para simular las partidas.

| Escenario | PNJ gana | Empates | Persona gana | Promedio observado | Valor inicial exacto |
|---|---:|---:|---:|---:|---:|
| Cripta | 4 781 | 679 | 4 540 | 0.0241 | 0.0264 |
| Puente | 4 804 | 0 | 5 196 | -0.0392 | -0.0330 |

El promedio observado se calcula restando las victorias de la persona a las victorias del PNJ y dividiendo entre 10 000. La diferencia absoluta con el valor exacto es de aproximadamente 0.0023 en la Cripta y 0.0062 en el Puente. Los promedios conservan el signo del valor inicial en ambos escenarios.

## Experimento 3: PNJ contra personas simuladas

Cada celda reporta `victorias del PNJ / empates / derrotas del PNJ`, en 1 000 partidas. Semilla base: 51.

La estrategia al azar elige uniformemente entre las acciones legales. La estrategia voraz calcula el puntaje esperado del estado que deja su acción y elige el mayor si juega el PNJ o el menor si juega la persona. Si la partida acaba usa +1, 0 o −1. Si sigue, en la Cripta usa `(PV del nigromante − PV del paladín) / 12`. En el Puente usa `(3 × columnas que le faltan a la exploradora + PV del goblin − PV de la exploradora) / 16`. Los divisores mantienen los puntajes de los estados en juego dentro del intervalo abierto (−1, 1).

### Cripta

| Persona | PNJ minimax | PNJ voraz | PNJ al azar |
|---|---|---|---|
| Al azar | 692 / 80 / 228 | 642 / 68 / 290 | 438 / 83 / 479 |
| Voraz | 502 / 67 / 431 | 490 / 46 / 464 | 283 / 59 / 658 |

### Puente

| Persona | PNJ minimax | PNJ voraz | PNJ al azar |
|---|---|---|---|
| Al azar | 977 / 0 / 23 | 961 / 0 / 39 | 940 / 0 / 60 |
| Voraz | 474 / 0 / 526 | 437 / 0 / 563 | 193 / 0 / 807 |

## Conclusiones

En estas simulaciones, el PNJ minimax obtuvo más victorias que las otras dos estrategias en las cuatro comparaciones. En la Cripta le sacó al PNJ voraz 50 victorias frente a la persona al azar y 12 frente a la persona voraz, por cada 1 000 partidas. En el Puente esas diferencias fueron 16 y 37.

En el Puente los tres PNJ ganaron al menos 940 partidas contra la exploradora al azar. Al usar una exploradora voraz, que en cada turno tiene en cuenta el avance hacia la salida, el PNJ al azar bajó a 193 victorias y minimax obtuvo 474. El límite de turnos favorece al goblin cuando la exploradora desaprovecha movimientos. La pequeña ventaja inicial calculada en el experimento 1 sigue siendo para el nigromante en la Cripta y para la exploradora en el Puente, cuando ambos lados juegan óptimamente.
