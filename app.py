import pygame
import random

pygame.init()

ANCHO = 800
ALTO = 600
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
        # creamos la representación gráfica (Surface) y el rect (colisiones/dibujo)
        self.image = pygame.Surface([ancho, alto])
        self.image.fill(color)
        self.rect = self.image.get_rect(topleft=(x, y))

        # Atributos que definen el estado de la entidad (encapsulados en la instancia)
        self.x = x
        self.y = y
        self.velocidad = 0
        self.vida = 100

    def update(self):
        # Método común para actualizar posición: las subclases sobreescriben (polimorfismo)
        self.rect.topleft = (self.x, self.y)

# Clase Jugador hereda de entidadJuego (herencia).
# - Herencia permite reutilizar la inicialización y la lógica común.
# - Polimorfismo: implementa su propia versión de update() para control por teclado.
class Jugador(entidadJuego):
    def __init__(self, x, y):
        # Llamada al constructor de la clase base para crear la surface/rect/atributos
        super().__init__(VERDE, 50, 50, x, y)
        self.velocidad = 5

    def update(self):
        # Esta versión de update cambia la posición según teclado;
        # el sistema de sprites llamará update() sin importar si es Jugador o Enemigo
        teclas = pygame.key.get_pressed()
        if teclas[pygame.K_LEFT]:
            self.x -= self.velocidad
        if teclas[pygame.K_RIGHT]:
            self.x += self.velocidad
        if teclas[pygame.K_UP]:
            self.y -= self.velocidad
        if teclas[pygame.K_DOWN]:
            self.y += self.velocidad

        # limitar dentro de la pantalla
        self.x = max(0, min(self.x, ANCHO - self.rect.width))
        self.y = max(0, min(self.y, ALTO - self.rect.height))
        self.rect.topleft = (self.x, self.y)

# Clase Enemigo también hereda de entidadJuego (otro ejemplo de herencia).
# - Cada enemigo define su propio comportamiento en update() (polimorfismo).
class Enemigo(entidadJuego):
    def __init__(self, x, y):
        super().__init__(ROJO, 50, 50, x, y)
        self.velocidad = random.randint(1, 3)

    def update(self):
        # movimiento automático hacia abajo; si sale de la pantalla se reposiciona
        self.y += self.velocidad
        if self.y > ALTO:
            self.y = -50
            self.x = random.randint(0, ANCHO - 50)
        self.rect.topleft = (self.x, self.y)

# bucle principal del juego
def main():
    # Uso de composición: los grupos de sprites contienen instancias de entidades
    todos_los_sprites = pygame.sprite.Group()

    # Instanciación: creamos un objeto Jugador (objeto concreto basado en la clase)
    jugador = Jugador(ANCHO // 2, ALTO - 60)
    todos_los_sprites.add(jugador)

    # Creamos varios objetos Enemigo y los añadimos al grupo
    grupo_enemigos = pygame.sprite.Group()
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

        # PRINCIPIO POO: llamamos update() en el grupo y cada objeto ejecuta su propia lógica.
        # Esto muestra polimorfismo: el mismo call (obj.update()) invoca comportamiento distinto
        # según la clase real del objeto (Jugador vs Enemigo).
        todos_los_sprites.update()

        # Lógica de colisiones: trabajamos con objetos (no con variables sueltas)
        colisiones = pygame.sprite.spritecollide(jugador, grupo_enemigos, True)
        if colisiones:
            # Accedemos y modificamos atributo encapsulado (vida) en la instancia jugador
            jugador.vida -= 10
            print(f"Vida del jugador: {jugador.vida}")
            if jugador.vida <= 0:
                print("¡Juego Terminado!")
                ejecutando = False

        # dibujo: el grupo sabe dibujar cada sprite usando su image/rect
        PANTALLA.fill(NEGRO)
        todos_los_sprites.draw(PANTALLA)

        pygame.display.flip()
        reloj.tick(60)

    pygame.quit()

if __name__ == "__main__":
    main()
