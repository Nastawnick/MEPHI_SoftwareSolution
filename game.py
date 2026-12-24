import random
import pygame
from config import WIDTH, HEIGHT, BACKGROUND, TEXT
from entities import Player, Bullet
from enemy import Enemy


class Game:
    def __init__(self):
        self.player = Player()
        self.bullets = Pool(Bullet, 20)
        self.enemies = [Enemy() for _ in range(8)]
        self.stars = [(random.randrange(WIDTH), random.randrange(HEIGHT)) for _ in range(80)]
        self.font = pygame.font.SysFont("arial", 16)
        self.score = 0
        self.checks = 0
        self.debug = False
        self.fps_limit = 60
        self.grid = Grid(48)
        self.use_grid = True
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))

    def on_key(self, key):
        if key == pygame.K_F1:
            self.debug = not self.debug
        if key == pygame.K_l:
            self.fps_limit = 20 if self.fps_limit == 60 else 60
        if key == pygame.K_EQUALS:
            self.enemies += [Enemy() for _ in range(50)]
        if key == pygame.K_g:
            self.use_grid = not self.use_grid

    def update(self, dt, keys):
        self.player.update(dt, keys)
        if keys[pygame.K_SPACE] and self.player.can_shoot():
            bullet = self.bullets.get()
            bullet.launch(self.player.x, self.player.y - 20)

        for bullet in self.bullets.active():
            bullet.update(dt)
        for enemy in self.enemies:
            enemy.update(dt, self.player)

        self.check_collisions()

    def check_collisions(self):
        self.checks = 0
        self.grid.clear()

        for enemy in self.enemies:
            self.grid.add(enemy)
        for bullet in self.bullets.active():
            enemies = self.grid.near(bullet.x, bullet.y)
            for enemy in enemies:
                self.checks += 1
                if collide(bullet, enemy):
                    self.bullets.active().remove(bullet)
                    self.on_hit(enemy)
                    break

    def on_hit(self, enemy):
        enemy.hit()
        if enemy.hp == 0:
            self.score += 1
            enemy.respawn()

    def draw(self, screen, fps):
        screen.fill(BACKGROUND)
        for star in self.stars:
            screen.set_at(star, (120, 130, 150))

        for obj in self.enemies + self.bullets.active():
            obj.draw(screen)
        self.player.draw(screen)

        if self.debug:
            self.x_lines_count = HEIGHT // self.grid.cell_size
            self.y_lines_count = WIDTH // self.grid.cell_size
            print(f"Drawing grid with {self.x_lines_count} x-lines and {self.y_lines_count} y-lines")
            for i in range(self.x_lines_count):
                pygame.draw.line(self.screen, (50, 50, 50), (0, i * self.grid.cell_size - 1), (WIDTH, i * self.grid.cell_size - 1), 1)

            for i in range(self.y_lines_count):
                pygame.draw.line(self.screen, (50, 50, 50), (i * self.grid.cell_size - 1, 0), (i * self.grid.cell_size - 1, HEIGHT), 1)
            
            for enemy in self.enemies:
                label = self.font.render(enemy.state.name, True, enemy.color)
                screen.blit(label, (enemy.x - label.get_width() / 2, enemy.y - 34))
        self.draw_hud(screen, fps)



    def draw_hud(self, screen, fps):
        lines = [
            f"FPS: {fps:.0f} (лимит {self.fps_limit}, клавиша L)",
            f"Создано пуль: {len(self.bullets.active())}",
            f"Врагов: {len(self.enemies)} (клавиша = добавляет 50)",
            f"Проверок столкновений: {self.checks} (Сетка, клавиша G)",
            f"Счёт: {self.score}",
        ]
        pygame.draw.rect(screen, (0, 0, 0), (0, 0, 380, 112))
        for i, line in enumerate(lines):
            screen.blit(self.font.render(line, True, TEXT), (10, 10 + i * 20))


def collide(a, b):
    distance = a.RADIUS + b.RADIUS
    return (a.x - b.x) ** 2 + (a.y - b.y) ** 2 < distance ** 2

class Pool:
    def __init__(self, create, size):
        self.create = create
        self.items = [create() for _ in range(size)]
    def get(self):
        for item in self.items:
            if not item.active:
                item.active = True
                return item
        item = self.create()
        item.active = True
        self.items.append(item)
        return item
    def active(self):
        return [item for item in self.items if item.active]

class Grid:
    def __init__(self, cell_size):
        self.cell_size = cell_size
        self.cells = {}

    def cell_of(self, x, y):
        return int(x // self.cell_size), int(y // self.cell_size)
    
    def clear(self):
        self.cells.clear()

    def add(self, obj):
        self.cells.setdefault(self.cell_of(obj.x, obj.y), []).append(obj)

    def near(self, x, y):
        cx, cy = self.cell_of(x, y)
        result = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                result += self.cells.get((cx + dx, cy + dy), [])
        return result