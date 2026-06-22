import pygame
import random
import math
import os
import sys


#  configuraciion del juego


TAMANO_CELDA = 24
LABERINTO_MIN = 8
LABERINTO_MAX = 20
FPS = 60
ANCHO = 900
ALTO = 900

COLOR_PARED = (40, 44, 72)
COLOR_PISO = (25, 25, 35)
COLOR_JUGADOR = (80, 200, 255)
COLOR_ENEMIGO = (255, 60, 60)
COLOR_LLAVE = (255, 215, 0)
COLOR_PUERTA = (180, 120, 60)
COLOR_TEXTO = (255, 255, 255)
COLOR_VIDA = (255, 60, 60)

VELOCIDAD_JUGADOR = 2.5
VIDAS_INICIALES = 3
VIDA_MAX = 5
TIEMPO_INMUNE = 180

VEL_ENEMIGO_BASE = 1.0
VEL_ENEMIGO_INC = 0.15
ENEMIGOS_BASE = 2
ENEMIGOS_POR_NIVEL = 1
RANGO_DETECCION = 5

TAM_JUGADOR = 20
TAM_ENEMIGO = 20
TAM_LLAVE = 16


# generador de laberintos
class GeneradorLaberinto:
    @staticmethod
    def generar(ancho, alto):
  
        gw = ancho * 2 + 1
        gh = alto * 2 + 1
        grid = [[True] * gw for _ in range(gh)]
        visitado = [[False] * ancho for _ in range(alto)]

        pila = [(0, 0)]
        visitado[0][0] = True
        grid[1][1] = False

        while pila:
            x, y = pila[-1]
            vecinos = []
            for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < ancho and 0 <= ny < alto and not visitado[ny][nx]:
                    vecinos.append((nx, ny, dx, dy))

            if vecinos:
                nx, ny, dx, dy = random.choice(vecinos)
                visitado[ny][nx] = True
                wx = x * 2 + 1 + dx
                wy = y * 2 + 1 + dy
                grid[wy][wx] = False
                grid[ny * 2 + 1][nx * 2 + 1] = False
                pila.append((nx, ny))
            else:
                pila.pop()

        GeneradorLaberinto._suavizar(grid, 0.15)
        return grid

    @staticmethod
    def _suavizar(grid, prob=0.15):
        h, w = len(grid), len(grid[0])
        for y in range(2, h - 1):
            for x in range(2, w - 1):
                if (x % 2) != (y % 2) and grid[y][x] and random.random() < prob:
                    grid[y][x] = False

    @staticmethod
    def obtener_pisos(grid):

        pos = []
        for y, fila in enumerate(grid):
            for x, celda in enumerate(fila):
                if not celda:
                    pos.append((x, y))
        return pos

#personajes

class Jugador:
    def __init__(self, gx, gy, textura=None):
        self.gx = gx
        self.gy = gy
        self.x = gx * TAMANO_CELDA + TAMANO_CELDA // 2
        self.y = gy * TAMANO_CELDA + TAMANO_CELDA // 2
        self.textura = textura
        self.velocidad = VELOCIDAD_JUGADOR
        self.tamano = TAM_JUGADOR

    def rect(self):
        return pygame.Rect(self.x - self.tamano//2, self.y - self.tamano//2, self.tamano, self.tamano)

    def mover(self, dx, dy, grid):
        if dx != 0:
            nx = self.x + dx * self.velocidad
            r = pygame.Rect(nx - self.tamano//2, self.y - self.tamano//2, self.tamano, self.tamano)
            if not self._colision(r, grid):
                self.x = nx
                self.gx = int(self.x / TAMANO_CELDA)
        if dy != 0:
            ny = self.y + dy * self.velocidad
            r = pygame.Rect(self.x - self.tamano//2, ny - self.tamano//2, self.tamano, self.tamano)
            if not self._colision(r, grid):
                self.y = ny
                self.gy = int(self.y / TAMANO_CELDA)

    def _colision(self, rect, grid):
        izq = max(0, int(rect.left / TAMANO_CELDA))
        der = min(len(grid[0]) - 1, int(rect.right / TAMANO_CELDA))
        arr = max(0, int(rect.top / TAMANO_CELDA))
        aba = min(len(grid) - 1, int(rect.bottom / TAMANO_CELDA))
        for y in range(arr, aba + 1):
            for x in range(izq, der + 1):
                if grid[y][x]:
                    wr = pygame.Rect(x * TAMANO_CELDA, y * TAMANO_CELDA, TAMANO_CELDA, TAMANO_CELDA)
                    if rect.colliderect(wr):
                        return True
        return False

    def dibujar(self, pantalla, ox, oy, visible=True):
        if not visible:
            return
        x, y = self.x + ox, self.y + oy
        if self.textura:
            r = self.textura.get_rect(center=(int(x), int(y)))
            pantalla.blit(self.textura, r)
        else:
            pygame.draw.circle(pantalla, COLOR_JUGADOR, (int(x), int(y)), self.tamano // 2)

class Enemigo:
    def __init__(self, gx, gy, textura=None, nivel=0):
        self.gx = gx
        self.gy = gy
        self.x = gx * TAMANO_CELDA + TAMANO_CELDA // 2
        self.y = gy * TAMANO_CELDA + TAMANO_CELDA // 2
        self.textura = textura
        self.velocidad = VEL_ENEMIGO_BASE + VEL_ENEMIGO_INC * nivel
        self.tamano = TAM_ENEMIGO
        self.dir = random.choice([(0, -1), (0, 1), (-1, 0), (1, 0)])
        self.timer = 0
        self.paciencia = random.randint(20, 60)

    def rect(self):
        return pygame.Rect(self.x - self.tamano//2, self.y - self.tamano//2, self.tamano, self.tamano)

    def actualizar(self, grid, px, py):
        self.timer += 1
        dx, dy = px - self.x, py - self.y
        dist = math.hypot(dx, dy)

        if dist < RANGO_DETECCION * TAMANO_CELDA:
            if abs(dx) > abs(dy):
                self.dir = (1 if dx > 0 else -1, 0)
            else:
                self.dir = (0, 1 if dy > 0 else -1)
        elif self.timer >= self.paciencia:
            self.dir = random.choice([(0, -1), (0, 1), (-1, 0), (1, 0)])
            self.timer = 0
            self.paciencia = random.randint(20, 60)

        nx = self.x + self.dir[0] * self.velocidad
        ny = self.y + self.dir[1] * self.velocidad
        r = pygame.Rect(nx - self.tamano//2, ny - self.tamano//2, self.tamano, self.tamano)

        if not self._colision(r, grid):
            self.x, self.y = nx, ny
            self.gx, self.gy = int(self.x / TAMANO_CELDA), int(self.y / TAMANO_CELDA)
        else:
            self.dir = random.choice([(0, -1), (0, 1), (-1, 0), (1, 0)])
            self.timer = 0

    def _colision(self, rect, grid):
        izq = max(0, int(rect.left / TAMANO_CELDA))
        der = min(len(grid[0]) - 1, int(rect.right / TAMANO_CELDA))
        arr = max(0, int(rect.top / TAMANO_CELDA))
        aba = min(len(grid) - 1, int(rect.bottom / TAMANO_CELDA))
        for y in range(arr, aba + 1):
            for x in range(izq, der + 1):
                if grid[y][x]:
                    wr = pygame.Rect(x * TAMANO_CELDA, y * TAMANO_CELDA, TAMANO_CELDA, TAMANO_CELDA)
                    if rect.colliderect(wr):
                        return True
        return False

    def dibujar(self, pantalla, ox, oy):
        x, y = self.x + ox, self.y + oy
        if self.textura:
            r = self.textura.get_rect(center=(int(x), int(y)))
            pantalla.blit(self.textura, r)
        else:
            s = self.tamano // 2
            pygame.draw.rect(pantalla, COLOR_ENEMIGO, (x - s, y - s, self.tamano, self.tamano))

class Llave:
    def __init__(self, gx, gy, textura=None):
        self.gx = gx
        self.gy = gy
        self.x = gx * TAMANO_CELDA + TAMANO_CELDA // 2
        self.y = gy * TAMANO_CELDA + TAMANO_CELDA // 2
        self.textura = textura
        self.tamano = TAM_LLAVE
        self.recolectada = False

    def rect(self):
        return pygame.Rect(self.x - self.tamano//2, self.y - self.tamano//2, self.tamano, self.tamano)

    def dibujar(self, pantalla, ox, oy, tick=0):
        if self.recolectada:
            return
        x = self.x + ox
        y = self.y + oy + int(math.sin(tick * 0.05) * 2)
        if self.textura:
            r = self.textura.get_rect(center=(int(x), int(y)))
            pantalla.blit(self.textura, r)
        else:
            pygame.draw.circle(pantalla, COLOR_LLAVE, (int(x), int(y)), self.tamano // 2)

class Puerta:
    def __init__(self, gx, gy, textura=None):
        self.gx = gx
        self.gy = gy
        self.x = gx * TAMANO_CELDA + TAMANO_CELDA // 2
        self.y = gy * TAMANO_CELDA + TAMANO_CELDA // 2
        self.textura = textura
        self.tamano = TAMANO_CELDA
        self.cerrada = True

    def rect(self):
        return pygame.Rect(self.x - self.tamano//2, self.y - self.tamano//2, self.tamano, self.tamano)

    def dibujar(self, pantalla, ox, oy):
        tx = self.x + ox - self.tamano // 2
        ty = self.y + oy - self.tamano // 2
        if self.textura:
            pantalla.blit(self.textura, (tx, ty))
        else:
            pygame.draw.rect(pantalla, COLOR_PUERTA, (tx, ty, self.tamano, self.tamano))
        if self.cerrada:
            cx, cy = self.x + ox, self.y + oy - 4
            pygame.draw.circle(pantalla, COLOR_LLAVE, (int(cx), int(cy)), 4)

class VidaExtra:
    def __init__(self, gx, gy, textura=None):
        self.gx = gx
        self.gy = gy
        self.x = gx * TAMANO_CELDA + TAMANO_CELDA // 2
        self.y = gy * TAMANO_CELDA + TAMANO_CELDA // 2
        self.textura = textura
        self.tamano = TAM_LLAVE
        self.recolectada = False

    def rect(self):
        return pygame.Rect(self.x - self.tamano//2, self.y - self.tamano//2, self.tamano, self.tamano)

    def dibujar(self, pantalla, ox, oy, tick=0):
        if self.recolectada:
            return
        x = self.x + ox
        y = self.y + oy + int(math.sin(tick * 0.05 + 3) * 2)
        if self.textura:
            r = self.textura.get_rect(center=(int(x), int(y)))
            pantalla.blit(self.textura, r)
        else:
            pygame.draw.circle(pantalla, COLOR_VIDA, (int(x), int(y)), self.tamano // 2)

# texturas


def generar_texturas(ruta):
    c = TAMANO_CELDA // 2
    ts = TAMANO_CELDA

    pared = pygame.Surface((ts, ts))
    pared.fill((60, 60, 90))
    for i in range(1, 3):
        pygame.draw.line(pared, (50, 50, 75), (0, i*8), (ts, i*8), 1)
    pygame.draw.line(pared, (50, 50, 75), (12, 0), (12, 8), 1)
    pygame.draw.line(pared, (50, 50, 75), (0, 8), (0, 16), 1)
    pygame.draw.line(pared, (50, 50, 75), (12, 16), (12, ts), 1)
    pygame.draw.line(pared, (70, 70, 100), (0, 0), (ts, 0), 1)
    pygame.image.save(pared, os.path.join(ruta, 'pared.png'))

    piso = pygame.Surface((ts, ts))
    piso.fill((30, 30, 40))
    pygame.draw.rect(piso, (35, 35, 45), (1, 1, ts-2, ts-2))
    pygame.draw.rect(piso, (25, 25, 35), (0, 0, ts, ts), 1)
    pygame.image.save(piso, os.path.join(ruta, 'piso.png'))

    jug = pygame.Surface((ts, ts), pygame.SRCALPHA)
    pygame.draw.circle(jug, (80, 200, 255), (c, c), 8)
    pygame.draw.circle(jug, (120, 220, 255), (c, c), 5)
    pygame.draw.circle(jug, (255, 255, 255), (c-3, c-2), 2)
    pygame.draw.circle(jug, (255, 255, 255), (c+3, c-2), 2)
    pygame.draw.circle(jug, (0, 0, 0), (c-3, c-2), 1)
    pygame.draw.circle(jug, (0, 0, 0), (c+3, c-2), 1)
    pygame.image.save(jug, os.path.join(ruta, 'jugador.png'))

    ene = pygame.Surface((ts, ts), pygame.SRCALPHA)
    pygame.draw.circle(ene, (220, 40, 40), (c, c), 9)
    pygame.draw.circle(ene, (240, 60, 60), (c, c), 6)
    pygame.draw.circle(ene, (255, 255, 0), (c-3, c-2), 3)
    pygame.draw.circle(ene, (255, 255, 0), (c+3, c-2), 3)
    pygame.draw.circle(ene, (0, 0, 0), (c-3, c-2), 1)
    pygame.draw.circle(ene, (0, 0, 0), (c+3, c-2), 1)
    pygame.draw.line(ene, (255, 255, 255), (c-4, c+3), (c-1, c+3), 2)
    pygame.draw.line(ene, (255, 255, 255), (c+1, c+3), (c+4, c+3), 2)
    pygame.image.save(ene, os.path.join(ruta, 'enemigo.png'))

    llave = pygame.Surface((ts, ts), pygame.SRCALPHA)
    pygame.draw.circle(llave, (255, 215, 0), (8, 8), 4, 2)
    pygame.draw.line(llave, (255, 215, 0), (8, 8), (18, 18), 2)
    pygame.draw.line(llave, (255, 215, 0), (18, 18), (18, 22), 2)
    pygame.draw.line(llave, (255, 215, 0), (15, 20), (18, 20), 2)
    pygame.draw.circle(llave, (255, 235, 100), (7, 7), 1)
    pygame.image.save(llave, os.path.join(ruta, 'llave.png'))

    vida = pygame.Surface((ts, ts), pygame.SRCALPHA)
    hc = ts // 2
    hr = 5
    pygame.draw.circle(vida, (80, 220, 80), (hc - hr, hc - hr//2), hr)
    pygame.draw.circle(vida, (80, 220, 80), (hc + hr, hc - hr//2), hr)
    pygame.draw.polygon(vida, (80, 220, 80), [
        (hc - int(hr*1.5), hc - hr//2 + 1),
        (hc + int(hr*1.5), hc - hr//2 + 1),
        (hc, hc + hr)
    ])
    pygame.draw.circle(vida, (160, 255, 160), (hc - hr + 1, hc - hr), 2)
    pygame.image.save(vida, os.path.join(ruta, 'vida.png'))

    puer = pygame.Surface((ts, ts))
    puer.fill((100, 60, 30))
    pygame.draw.line(puer, (90, 50, 25), (0, 8), (ts, 8), 1)
    pygame.draw.line(puer, (90, 50, 25), (0, 16), (ts, 16), 1)
    pygame.draw.circle(puer, (200, 170, 80), (18, 12), 2)
    pygame.draw.rect(puer, (80, 40, 20), (0, 0, ts, ts), 1)
    pygame.image.save(puer, os.path.join(ruta, 'puerta.png'))


def cargar_texturas(ruta):
    texturas = {}
    for nombre in ['pared', 'piso', 'jugador', 'enemigo', 'llave', 'puerta', 'vida']:
        try:
            texturas[nombre] = pygame.image.load(os.path.join(ruta, f'{nombre}.png')).convert_alpha()
        except Exception:
            texturas[nombre] = None
    return texturas

#  clase para el juego principal, maneja la lógica, eventos y renderizado


class Juego:
    def __init__(self, pantalla):
        self.pantalla = pantalla
        self.reloj = pygame.time.Clock()
        self.fuente = pygame.font.Font(None, 36)
        self.fuente_grande = pygame.font.Font(None, 48)

        self.ejecutando = True
        self.nivel = 0
        self.tick_anim = 0
        self.estado = 'menu'
        self.mensaje = ""
        self.mensaje_timer = 0
        self.vidas = VIDAS_INICIALES
        self.inmune_timer = 0
        self.cuadricula = None

        ruta_t = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'texturas')
        if not os.path.exists(ruta_t):
            os.makedirs(ruta_t)
        archivos = ['pared.png', 'piso.png', 'jugador.png', 'enemigo.png', 'llave.png', 'puerta.png', 'vida.png']
        if not all(os.path.exists(os.path.join(ruta_t, f)) for f in archivos):
            generar_texturas(ruta_t)

        self.texturas = cargar_texturas(ruta_t)

    def _distancia(self, a, b):
        return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2

    def cargar_nivel(self):
        self.nivel += 1
        self.tick_anim = 0

        tamano = min(LABERINTO_MIN + (self.nivel - 1) * 2, LABERINTO_MAX)
        self.cuadricula = GeneradorLaberinto.generar(tamano, tamano)
        self.gw = len(self.cuadricula[0])
        self.gh = len(self.cuadricula)

        self.ox = (ANCHO - self.gw * TAMANO_CELDA) // 2
        self.oy = (ALTO - self.gh * TAMANO_CELDA) // 2

        posiciones = GeneradorLaberinto.obtener_pisos(self.cuadricula)
        random.shuffle(posiciones)

        inicio = posiciones[0]

        posiciones.sort(key=lambda p: self._distancia(p, inicio), reverse=True)
        puerta_pos = posiciones[0]

        posiciones.sort(key=lambda p: self._distancia(p, inicio))
        mitad = len(posiciones) // 2
        llave_pos = posiciones[mitad]

        self.jugador = Jugador(inicio[0], inicio[1], self.texturas.get('jugador'))
        self.puerta = Puerta(puerta_pos[0], puerta_pos[1], self.texturas.get('puerta'))
        self.llave = Llave(llave_pos[0], llave_pos[1], self.texturas.get('llave'))
        self.tiene_llave = False
        self.estado = 'jugando'

        posiciones.sort(key=lambda p: self._distancia(p, inicio))
        n_vidas = min(1 + (self.nivel - 1) // 2, 3)
        ocupados = {inicio, puerta_pos, llave_pos}
        self.vidas_items = []
        for i in range(n_vidas):
            idx = min((i + 1) * (len(posiciones) // (n_vidas + 2)), len(posiciones) - 1)
            p = posiciones[idx]
            while p in ocupados and idx > 0:
                idx -= 1
                p = posiciones[idx]
            if p not in ocupados:
                self.vidas_items.append(VidaExtra(p[0], p[1], self.texturas.get('vida')))
                ocupados.add(p)

        cantidad = min(ENEMIGOS_BASE + (self.nivel - 1) * ENEMIGOS_POR_NIVEL, len(posiciones) - len(ocupados))
        candidatos = [p for p in posiciones if p not in ocupados]
        random.shuffle(candidatos)
        self.enemigos = []
        for i in range(min(cantidad, len(candidatos))):
            p = candidatos[i]
            self.enemigos.append(Enemigo(p[0], p[1], self.texturas.get('enemigo'), self.nivel - 1))

        self.mensaje = f"Nivel {self.nivel}"
        self.mensaje_timer = 90

    def manejar_eventos(self):
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                self.ejecutando = False
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    self.ejecutando = False
                elif e.key == pygame.K_SPACE and self.estado == 'menu':
                    self.vidas = VIDAS_INICIALES
                    self.cargar_nivel()
                elif e.key == pygame.K_r and self.estado == 'game_over':
                    self.vidas = VIDAS_INICIALES
                    self.inmune_timer = 0
                    self.nivel = 0
                    self.estado = 'menu'
                elif e.key == pygame.K_SPACE and self.estado == 'ganado':
                    self.cargar_nivel()

        if self.estado == 'jugando':
            teclas = pygame.key.get_pressed()
            dx = dy = 0
            if teclas[pygame.K_UP] or teclas[pygame.K_w]:
                dy = -1
            if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
                dy = 1
            if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
                dx = -1
            if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
                dx = 1
            if dx and dy:
                dx *= 0.7071
                dy *= 0.7071
            self.jugador.mover(dx, dy, self.cuadricula)

    def actualizar(self):
        if self.estado != 'jugando':
            return

        self.tick_anim += 1

        if self.inmune_timer > 0:
            self.inmune_timer -= 1

        for en in self.enemigos:
            en.actualizar(self.cuadricula, self.jugador.x, self.jugador.y)

        if not self.llave.recolectada:
            if self.jugador.rect().colliderect(self.llave.rect()):
                self.llave.recolectada = True
                self.tiene_llave = True
                self.mensaje = "Llave obtenida!"
                self.mensaje_timer = 60

        for v in self.vidas_items:
            if not v.recolectada and self.jugador.rect().colliderect(v.rect()):
                v.recolectada = True
                if self.vidas < VIDA_MAX:
                    self.vidas += 1
                self.mensaje = "Vida extra!"
                self.mensaje_timer = 60

        pr = self.jugador.rect()
        if pr.colliderect(self.puerta.rect()):
            if self.tiene_llave:
                self.estado = 'ganado'
                self.mensaje = f"Nivel {self.nivel} Completado!"
                self.mensaje_timer = 0
            else:
                self.mensaje = "Necesitas la llave!"
                self.mensaje_timer = 60

        for en in self.enemigos:
            if pr.colliderect(en.rect()):
                if self.inmune_timer <= 0:
                    self.vidas -= 1
                    self.inmune_timer = TIEMPO_INMUNE
                    if self.vidas <= 0:
                        self.estado = 'game_over'
                        self.mensaje = "Game Over!"
                        self.mensaje_timer = 0
                    else:
                        self.mensaje = f"Te quedan {self.vidas} vidas!"
                        self.mensaje_timer = 60
                break

        if self.mensaje_timer > 0:
            self.mensaje_timer -= 1
            if self.mensaje_timer == 0:
                self.mensaje = ""

    def _dibujar_corazon(self, pantalla, cx, cy, tam, color):
        r = tam // 2
        pygame.draw.circle(pantalla, color, (cx - r, cy - r//2), r)
        pygame.draw.circle(pantalla, color, (cx + r, cy - r//2), r)
        puntos = [(cx - int(r*1.5), cy - r//2 + 1),
                  (cx + int(r*1.5), cy - r//2 + 1),
                  (cx, cy + r)]
        pygame.draw.polygon(pantalla, color, puntos)

    def _dibujar_menu(self):
        cx, cy = ANCHO // 2, ALTO // 2
        titulo = self.fuente_grande.render("LABERINTO", True, COLOR_LLAVE)
        r = titulo.get_rect(center=(cx, cy - 120))
        self.pantalla.blit(titulo, r)

        subt = self.fuente.render("Escape del Laberinto", True, COLOR_TEXTO)
        r = subt.get_rect(center=(cx, cy - 70))
        self.pantalla.blit(subt, r)

        for i in range(3):
            self._dibujar_corazon(self.pantalla, cx - 40 + i * 40, cy - 15, 16, (255, 80, 80))
        ene_rect = pygame.Rect(cx + 60, cy - 28, 24, 24)
        pygame.draw.rect(self.pantalla, COLOR_ENEMIGO, ene_rect)
        llave_c = (cx + 110, cy - 16)
        pygame.draw.circle(self.pantalla, COLOR_LLAVE, llave_c, 8)

        iniciar = self.fuente.render("Presiona ESPACIO para jugar", True, COLOR_TEXTO)
        r = iniciar.get_rect(center=(cx, cy + 40))
        self.pantalla.blit(iniciar, r)

        controles = self.fuente.render("WASD / Flechas para moverte", True, (180, 180, 180))
        r = controles.get_rect(center=(cx, cy + 80))
        self.pantalla.blit(controles, r)

        obj1 = self.fuente.render("Consigue la llave  y llega a la puerta", True, (150, 150, 150))
        r = obj1.get_rect(center=(cx, cy + 120))
        self.pantalla.blit(obj1, r)

        obj2 = self.fuente.render("Recoge vidas extras  para no morir", True, (150, 150, 150))
        r = obj2.get_rect(center=(cx, cy + 150))
        self.pantalla.blit(obj2, r)

        salir = self.fuente.render("ESC para salir", True, (120, 120, 120))
        r = salir.get_rect(center=(cx, ALTO - 40))
        self.pantalla.blit(salir, r)

    def dibujar(self):
        self.pantalla.fill((0, 0, 0))

        if self.cuadricula is not None:
            for y, fila in enumerate(self.cuadricula):
                for x, celda in enumerate(fila):
                    tx = x * TAMANO_CELDA + self.ox
                    ty = y * TAMANO_CELDA + self.oy
                    if celda:
                        tex = self.texturas.get('pared')
                        if tex:
                            self.pantalla.blit(tex, (tx, ty))
                        else:
                            pygame.draw.rect(self.pantalla, COLOR_PARED, (tx, ty, TAMANO_CELDA, TAMANO_CELDA))
                    else:
                        tex = self.texturas.get('piso')
                        if tex:
                            self.pantalla.blit(tex, (tx, ty))
                        else:
                            pygame.draw.rect(self.pantalla, COLOR_PISO, (tx, ty, TAMANO_CELDA, TAMANO_CELDA))

            self.llave.dibujar(self.pantalla, self.ox, self.oy, self.tick_anim)
            for v in self.vidas_items:
                v.dibujar(self.pantalla, self.ox, self.oy, self.tick_anim)
            self.puerta.dibujar(self.pantalla, self.ox, self.oy)
            for en in self.enemigos:
                en.dibujar(self.pantalla, self.ox, self.oy)

            if self.inmune_timer > 0:
                visible = (self.inmune_timer % 10) < 7
            else:
                visible = True
            self.jugador.dibujar(self.pantalla, self.ox, self.oy, visible)

            nivel_t = self.fuente.render(f"Nivel: {self.nivel}", True, COLOR_TEXTO)
            self.pantalla.blit(nivel_t, (10, 10))

            label_v = self.fuente.render("Vidas:", True, COLOR_TEXTO)
            self.pantalla.blit(label_v, (10, 38))
            for i in range(self.vidas):
                self._dibujar_corazon(self.pantalla, 120 + i * 28, 46, 12, COLOR_VIDA)

            ks = "SI" if self.tiene_llave else "NO"
            kc = COLOR_LLAVE if self.tiene_llave else COLOR_TEXTO
            llave_t = self.fuente.render(f"Llave: {ks}", True, kc)
            self.pantalla.blit(llave_t, (10, 66))

            if self.mensaje:
                msg = self.fuente_grande.render(self.mensaje, True, COLOR_TEXTO)
                mr = msg.get_rect(center=(ANCHO // 2, 50))
                self.pantalla.blit(msg, mr)

            if self.estado == 'ganado':
                s = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
                s.fill((0, 0, 0, 160))
                self.pantalla.blit(s, (0, 0))
                t1 = self.fuente_grande.render(f"Nivel {self.nivel} Completado!", True, COLOR_LLAVE)
                r1 = t1.get_rect(center=(ANCHO//2, ALTO//2 - 30))
                self.pantalla.blit(t1, r1)
                t2 = self.fuente.render("Presiona ESPACIO para continuar", True, COLOR_TEXTO)
                r2 = t2.get_rect(center=(ANCHO//2, ALTO//2 + 30))
                self.pantalla.blit(t2, r2)
            elif self.estado == 'game_over':
                s = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
                s.fill((0, 0, 0, 160))
                self.pantalla.blit(s, (0, 0))
                t1 = self.fuente_grande.render("Game Over!", True, COLOR_ENEMIGO)
                r1 = t1.get_rect(center=(ANCHO//2, ALTO//2 - 30))
                self.pantalla.blit(t1, r1)
                t2 = self.fuente.render("Presiona R para reiniciar", True, COLOR_TEXTO)
                r2 = t2.get_rect(center=(ANCHO//2, ALTO//2 + 30))
                self.pantalla.blit(t2, r2)

        if self.estado == 'menu':
            self._dibujar_menu()

        pygame.display.flip()

    def ejecutar(self):
        while self.ejecutando:
            self.manejar_eventos()
            self.actualizar()
            self.dibujar()
            self.reloj.tick(FPS)
        pygame.quit()
        sys.exit()

#iniciar

if __name__ == "__main__":
    pygame.init()
    pygame.display.set_caption("Laberinto - Escape del Laberinto")
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    juego = Juego(pantalla)
    juego.ejecutar()
