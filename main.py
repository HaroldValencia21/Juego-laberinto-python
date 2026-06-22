import sys
import os

if __name__ == "__main__":
    ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "laberinto")
    sys.path.insert(0, ruta)
    os.chdir(ruta)

    from juego import Juego
    import pygame

    pygame.init()
    pygame.display.set_caption("Laberinto - Escape del Laberinto")
    pantalla = pygame.display.set_mode((900, 900))

    juego = Juego(pantalla)
    juego.ejecutar()
