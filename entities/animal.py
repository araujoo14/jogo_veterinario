import random
import pygame
from settings import ANIMAL_SPEED


class Animal:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 16, 13)
        self.base_x = x
        self.base_y = y
        self.speed = ANIMAL_SPEED

        self.direction = random.choice(["left", "right", "up", "down"])
        self.move_timer = 0
        self.blink_timer = 0
        self.blink = False

        self.follow_player = False

        # estados do tratamento
        self.cleaned = False
        self.bandaged = False
        self.watered = False
        self.calmed = False
        self.hurt = True

        self.shake_timer = 0
        self.bob_offset = 0

    def is_fully_healed(self):
        return self.cleaned and self.bandaged and self.watered and self.calmed

    def update(self, dt, player_rect=None):
        self.blink_timer += dt
        if self.blink_timer >= 0.75:
            self.blink_timer = 0
            self.blink = not self.blink

        self.shake_timer += dt
        self.bob_offset = 1 if int(self.shake_timer * 6) % 2 == 0 else 0

        if self.is_fully_healed():
            self.hurt = False

        if self.follow_player and player_rect:
            self.follow(dt, player_rect)
            return

        self.move_timer += dt
        if self.move_timer >= 1.0:
            self.move_timer = 0
            self.direction = random.choice(["left", "right", "up", "down", "idle", "idle"])

        base_speed = self.speed
        if self.hurt:
            base_speed *= 0.35
        elif self.calmed:
            base_speed *= 0.8

        dx = 0
        dy = 0
        step = base_speed * dt

        if self.direction == "left":
            dx = -step
        elif self.direction == "right":
            dx = step
        elif self.direction == "up":
            dy = -step
        elif self.direction == "down":
            dy = step

        new_x = self.rect.x + int(dx)
        new_y = self.rect.y + int(dy)

        if abs(new_x - self.base_x) <= 20:
            self.rect.x = new_x
        if abs(new_y - self.base_y) <= 14:
            self.rect.y = new_y

    def follow(self, dt, player_rect):
        px, py = player_rect.center
        ax, ay = self.rect.center

        dx = px - ax
        dy = py - ay
        dist = max(1, (dx * dx + dy * dy) ** 0.5)

        if dist > 20:
            self.rect.x += int((dx / dist) * self.speed * dt * 0.9)
            self.rect.y += int((dy / dist) * self.speed * dt * 0.9)

    def draw(self, surface):
        x = self.rect.x
        y = self.rect.y

        if self.hurt:
            x += -1 if int(self.shake_timer * 14) % 2 == 0 else 1

        y_draw = y - (0 if self.hurt else self.bob_offset)

        pygame.draw.ellipse(surface, (0, 0, 0), (x + 1, y_draw + 11, 14, 3))

        body = (237, 224, 203) if self.hurt else (247, 235, 216)
        ear = (220, 194, 176)
        paw = (192, 168, 146)

        # corpo
        pygame.draw.rect(surface, body, (x + 4, y_draw + 5, 8, 5))
        pygame.draw.rect(surface, body, (x + 3, y_draw + 3, 10, 4))
        pygame.draw.rect(surface, body, (x + 5, y_draw + 1, 6, 5))

        # orelhas
        pygame.draw.rect(surface, ear, (x + 5, y_draw, 2, 2))
        pygame.draw.rect(surface, ear, (x + 9, y_draw, 2, 2))

        # patas
        pygame.draw.rect(surface, paw, (x + 5, y_draw + 10, 1, 2))
        pygame.draw.rect(surface, paw, (x + 9, y_draw + 10, 1, 2))

        # rabinho
        tail_color = (255, 220, 220) if self.calmed else paw
        pygame.draw.rect(surface, tail_color, (x + 12, y_draw + 6, 2, 1))

        if not self.blink:
            pygame.draw.rect(surface, (28, 28, 28), (x + 6, y_draw + 3, 1, 1))
            pygame.draw.rect(surface, (28, 28, 28), (x + 9, y_draw + 3, 1, 1))

        nose_color = (133, 90, 90) if not self.calmed else (160, 110, 110)
        pygame.draw.rect(surface, nose_color, (x + 7, y_draw + 4, 2, 1))

        # sujeira/ferida visual
        if not self.cleaned:
            pygame.draw.rect(surface, (120, 95, 80), (x + 4, y_draw + 8, 2, 2))

        # curativo
        if self.bandaged:
            pygame.draw.rect(surface, (236, 236, 230), (x + 10, y_draw + 5, 4, 3))
            pygame.draw.line(surface, (192, 84, 84), (x + 10, y_draw + 6), (x + 13, y_draw + 6), 1)
        elif self.hurt:
            pygame.draw.rect(surface, (170, 70, 70), (x + 11, y_draw + 6, 2, 1))

        # sinal de água
        if self.watered:
            pygame.draw.rect(surface, (130, 200, 255), (x + 2, y_draw + 2, 1, 2))

        # brilho calmo
        if self.calmed:
            pygame.draw.rect(surface, (255, 235, 180), (x + 1, y_draw + 1, 1, 1))
            pygame.draw.rect(surface, (255, 235, 180), (x + 13, y_draw + 2, 1, 1))