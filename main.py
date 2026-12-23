import pygame
from config import WIDTH, HEIGHT
from game import Game

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Космический тир")
clock = pygame.time.Clock()
game = Game()

running = True
while running:
    dt = clock.tick(game.fps_limit) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            game.on_key(event.key)

    game.update(dt, pygame.key.get_pressed())
    game.draw(screen, clock.get_fps())
    pygame.display.flip()

pygame.quit()
