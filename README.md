# Proyecto: minimax con decisiones aleatorias

Se implementaron las opciones 1 (La cripta del nigromante) y 2 (Emboscada en el puente), como pide el enunciado al escoger dos escenarios.

## Requisitos

Python 3.10 o superior. No se requieren librerías externas.

## Ejecutar una partida

Desde esta carpeta:

```powershell
python main.py
```

Seleccione el escenario y una semilla entera. Con la misma semilla y las mismas acciones de la persona, los dados producen la misma partida. La consola muestra la cara que salió en cada tirada.

En el Puente se muestra un tablero de 3 filas por 5 columnas en cada turno: `E` es la exploradora, `G` el goblin, `S` la salida y `.` una casilla libre. La exploradora gana al llegar a cualquier casilla de la columna 5.

En el turno del PNJ se imprimen los valores exactos, la acción elegida y el tiempo. El conteo de nodos incluye el estado actual, los estados consultados (también los que se recuperan de la caché) y los nodos de azar visitados.

Después de cada jugada del PNJ, la consola espera a que pulses Enter. Puedes leer la acción, la tirada y el efecto antes de continuar.

Para repetir la partida del informe, seleccione Cripta (`1`), ingrese la semilla `315` y elija las acciones `2, 2, 4` en los turnos de la persona.

## Ejecutar experimentos

```powershell
python experimentos.py
```

El comando anterior corre los tres experimentos para ambos escenarios: 10 000 partidas minimax contra minimax y 1 000 por cada combinación del tercer experimento. Para una comprobación rápida se pueden reducir los números, por ejemplo:

```powershell
python experimentos.py --escenario 1 --minimax-partidas 100 --comparacion-partidas 20
```

## Organización

- `juego.py`: reglas, estados, acciones legales, desenlaces y probabilidades exactas.
- `ia.py`: expectiminimax (MAX, MIN y AZAR) y política voraz.
- `interfaz.py`: partida de consola y presentación de resultados.
- `main.py`: entrada del juego.
- `experimentos.py`: los tres experimentos solicitados.
- `informe.md`: análisis y resultados del proyecto.

