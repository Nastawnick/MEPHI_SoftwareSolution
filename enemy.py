import random
import pygame
from config import WIDTH, HEIGHT


class Enemy:
    RADIUS = 14

    def __init__(self):
        self.respawn()
        self.state = Patrol()
        self.color = self.state.color

    def respawn(self):
        self.state = Patrol()
        self.color = self.state.color
        self.x = random.uniform(40, WIDTH - 40)
        self.y = random.uniform(40, 200)
        self.direction = random.choice([-1, 1])
        self.hp = 3
        self.flash = 0         # кадров белой вспышки после попадания
        self.SPEED = 120 #пикселей в секунду

    def update(self, dt, player):
        # self.flash -= 1
        # if self.state == "патруль":
        #     self.x += self.direction * self.SPEED * dt
        #     if self.x < 20 or self.x > WIDTH - 20:
        #         self.direction *= -1
        #     if abs(player.x - self.x) < 100:
        #         self.state = "погоня"
        # elif self.state == "погоня":
        #     self.x += (player.x - self.x) * 0.03 * dt
        #     self.y += self.SPEED // 2 * dt
        #     if self.y > HEIGHT / 2:
        #         self.respawn()     # TODO: вместо этого — атака
        #     if abs(player.x - self.x) > 200:
        #         self.state = "патруль"
        new_state = self.state.update(self, player, dt)
        if new_state:
            self.state = new_state
            self.color = new_state.color

    def hit(self):
        self.hp -= 1
        self.flash = 6
        if self.hp == 1:
            self.state = Flee()
            self.color = self.state.color

    # def color(self):
    #     if self.flash > 0:
    #         return (255, 255, 255)
    #     if self.state == "патруль":
    #         return (60, 180, 190)
    #     return (240, 160, 60)

    def draw(self, screen):
        radius = self.RADIUS - (3 - self.hp) * 3   # чем меньше жизней, тем меньше круг
        pygame.draw.circle(screen, self.color, (self.x, self.y), radius)

class Patrol:
    name = "патруль"
    color = (60, 180, 190)
    def update(self, enemy, player, dt):
        enemy.x += enemy.direction * 120 * dt
        if enemy.x < 20 or enemy.x > WIDTH - 20:
            enemy.direction *= -1
        if abs(player.x - enemy.x) < 100:
            return Chase()

class Chase:
    name = "погоня"
    color = (240, 160, 60)
    def update(self, enemy, player, dt):
        enemy.x += (player.x - enemy.x) * 2 * dt
        enemy.y += 60 * dt
        if enemy.y > HEIGHT / 2:
            return Attack()
        if abs(player.x - enemy.x) > 200:
            return Patrol()
        
class Attack:
    name = "атака"
    color = (230, 70, 70)
    def update(self, enemy, player, dt):
        enemy.y += 400 * dt
        if enemy.y > HEIGHT + 20:
            enemy.respawn()
            return Patrol()

class Flee():
    name = "бегство"
    color = (128, 0, 128)
    time = 0
    def update(self, enemy, player, dt):
        self.time += dt
        if self.time > 2:
            self.time = 0
            return Patrol()
        enemy.y -= 100 * dt
        if enemy.y < 0:
            enemy.respawn()
            return Patrol()
