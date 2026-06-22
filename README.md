# LABERINTO 

Un juego en 2D hecho con Python y Pygame donde debes escapar de laberintos generados aleatoriamente, esquivando enemigos y recolectando llaves para abrir la puerta de salida.

## Requisitos

- Python 3.10+
- Pygame 2.x


pip install pygame


## Como jugar


python main.py


O directamente:


python laberinto/juego.py


## Controles

| Tecla                  |                              Accion |
|-------                 |                             --------|
| W / Flecha arriba      | Mover arriba                        |
| S / Flecha abajo       | Mover abajo                         |
| A / Flecha izquierda   | Mover izquierda                     |
| D / Flecha derecha     | Mover derecha                       |
| ESPACIO                | Iniciar juego / Siguiente nivel     |
| R                      | Reiniciar desde el menu (al perder) |
| ESC                    | Salir del juego                     |



## Funciones principales

- `GeneradorLaberinto.generar(ancho, alto)` - Genera laberintos aleatorios con DFS
- `GeneradorLaberinto._suavizar(grid, prob)` - Crea caminos alternativos quitando paredes
- `generar_texturas(ruta)` - Genera automaticamente las imagenes del juego
- `cargar_texturas(ruta)` - Carga las texturas desde archivos PNG
- `Juego.cargar_nivel()` - Prepara un nuevo nivel con posiciones de jugador, llave, puerta, vidas y enemigos
- `Juego.manejar_eventos()` - Procesa teclas y eventos del jugador
- `Juego.actualizar()` - Actualiza la logica del juego cada frame
- `Juego.dibujar()` - Renderiza todo en pantalla
- `Juego._dibujar_menu()` - Muestra la pantalla de inicio
- `Juego._dibujar_corazon()` - Dibuja el icono de corazones


