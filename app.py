import pygame
import random
import math

pygame.init()

ANCHO = 900
ALTO = 800
TITULO = "Juego Simple"
PANTALLA = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption(TITULO)
BLANCO = (255, 255, 255)
ROJO = (255, 0, 0)
VERDE = (0, 255, 0)
NEGRO = (0, 0, 0)


# Clase base que representa cualquier entidad del juego.
# Uso de POO:
# - Encapsulamiento: atributos (image, rect, x, y, velocidad, vida) están en la instancia.
# - Reutilización / abstracción: esta clase centraliza la creación de la surface y rect.
class entidadJuego(pygame.sprite.Sprite):
    def __init__(self, color, ancho, alto, x, y):
        super().__init__()
        self.image = pygame.Surface([ancho, alto])
        self.image.fill(color)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.x = x
        self.y = y
        self.velocidad = 0
        self.vida = 100

    def update(self):
        # Método que pueden sobreescribir las subclases (polimorfismo)
        self.rect.topleft = (self.x, self.y)


# Proyectil: hereda de entidadJuego. Su comportamiento de movimiento está
# encapsulado en la propia clase (cada proyectil sabe moverse).
class Proyectil(entidadJuego):
    def __init__(self, x, y, dir_x, dir_y):
        # tamaño pequeño y color blanco
        super().__init__(BLANCO, 8, 8, x - 4, y - 4)
        self.velocidad = 10

        # Normalizar dirección para evitar mayor velocidad en diagonales
        longitud = math.hypot(dir_x, dir_y)
        if longitud == 0:
            # dirección por defecto (arriba) si no se pasó ninguna
            dir_x, dir_y = 0, -1
            longitud = 1
        self.dir_x = (dir_x / longitud) * self.velocidad
        self.dir_y = (dir_y / longitud) * self.velocidad

    def update(self):
        # El proyectil actualiza su propia posición
        self.x += self.dir_x
        self.y += self.dir_y
        self.rect.topleft = (self.x, self.y)

        # destruir si sale de la pantalla
        if (self.rect.bottom < 0 or self.rect.top > ALTO or
                self.rect.right < 0 or self.rect.left > ANCHO):
            self.kill()


class Jugador(entidadJuego):
    def __init__(self, x, y):
        super().__init__(VERDE, 50, 50, x, y)
        self.velocidad = 5

    def update(self):
        # Movimiento: WASD (corregido)
        mover = pygame.key.get_pressed()
        if mover[pygame.K_d]:  # derecha
            self.x += self.velocidad
        if mover[pygame.K_a]:  # izquierda
            self.x -= self.velocidad
        if mover[pygame.K_w]:  # arriba
            self.y -= self.velocidad
        if mover[pygame.K_s]:  # abajo
            self.y += self.velocidad

        # limitar dentro de la pantalla
        self.x = max(0, min(self.x, ANCHO - self.rect.width))
        self.y = max(0, min(self.y, ALTO - self.rect.height))
        self.rect.topleft = (self.x, self.y)


class Enemigo(entidadJuego):
    def __init__(self, x, y):
        super().__init__(ROJO, 50, 50, x, y)
        self.velocidad = random.randint(1, 3)

    def update(self):
        self.y += self.velocidad
        if self.y > ALTO:
            self.y = -50
            self.x = random.randint(0, ANCHO - 50)
        self.rect.topleft = (self.x, self.y)


def main():
    todos_los_sprites = pygame.sprite.Group()
    grupo_enemigos = pygame.sprite.Group()
    grupo_proyectiles = pygame.sprite.Group()  # grupo para proyectiles

    jugador = Jugador(ANCHO // 2, ALTO - 60)
    todos_los_sprites.add(jugador)

    for i in range(5):
        enemigo = Enemigo(random.randint(0, ANCHO - 50), random.randint(-150, -50))
        todos_los_sprites.add(enemigo)
        grupo_enemigos.add(enemigo)

    reloj = pygame.time.Clock()
    ejecutando = True

    while ejecutando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                ejecutando = False

            # Disparo solo cuando se presiona la tecla (no cada frame).
            # Usamos las flechas para disparar: ← → ↑ ↓
            if evento.type == pygame.KEYDOWN:
                dir_x, dir_y = 0, 0
                if evento.key == pygame.K_RIGHT:
                    dir_x = 1
                elif evento.key == pygame.K_LEFT:
                    dir_x = -1
                elif evento.key == pygame.K_UP:
                    dir_y = -1
                elif evento.key == pygame.K_DOWN:
                    dir_y = 1

                # Si se pulsó alguna flecha, crear proyectil desde el centro del jugador
                if dir_x != 0 or dir_y != 0:
                    start_x = jugador.rect.centerx
                    start_y = jugador.rect.centery
                    nuevo_proyectil = Proyectil(start_x, start_y, dir_x, dir_y)
                    grupo_proyectiles.add(nuevo_proyectil)
                    todos_los_sprites.add(nuevo_proyectil)

        # Actualizar todos los sprites (polimorfismo: cada clase define su update)
        todos_los_sprites.update()

        # Colisiones: proyectil vs enemigo
        impactos = pygame.sprite.groupcollide(grupo_proyectiles, grupo_enemigos, True, True)
        if impactos:
            # puedes sumar puntos, crear efectos, etc.
            pass

        # Colisiones: enemigo vs jugador
        colisiones = pygame.sprite.spritecollide(jugador, grupo_enemigos, True)
        if colisiones:
            jugador.vida -= 10
            print(f"Vida del jugador: {jugador.vida}")
            if jugador.vida <= 0:
                print("¡Juego Terminado!")
                ejecutando = False

        PANTALLA.fill(NEGRO)
        todos_los_sprites.draw(PANTALLA)
        pygame.display.flip()
        reloj.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
