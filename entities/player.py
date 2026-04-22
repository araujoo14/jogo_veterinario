import pygame
from settings import PLAYER_SPEED


class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 14, 18)
        self.hitbox = pygame.Rect(x + 2, y + 10, 10, 8)
        self.speed = PLAYER_SPEED
        self.direction = "down"
        self.anim_timer = 0
        self.step = 0

    def update(self, dt, keys, collisions, blocked=False):
        if blocked:
            return

        dx = 0
        dy = 0

        if keys[pygame.K_a]:
            dx = -self.speed * dt
            self.direction = "left"
        elif keys[pygame.K_d]:
            dx = self.speed * dt
            self.direction = "right"

        if keys[pygame.K_w]:
            dy = -self.speed * dt
            self.direction = "up"
        elif keys[pygame.K_s]:
            dy = self.speed * dt
            self.direction = "down"

        if dx != 0 or dy != 0:
            self.anim_timer += dt
            if self.anim_timer >= 0.16:
                self.anim_timer = 0
                self.step = 1 - self.step

        self.move(dx, dy, collisions)

    def move(self, dx, dy, collisions):
        self.hitbox.x += int(dx)
        for wall in collisions:
            if self.hitbox.colliderect(wall):
                if dx > 0:
                    self.hitbox.right = wall.left
                elif dx < 0:
                    self.hitbox.left = wall.right

        self.hitbox.y += int(dy)
        for wall in collisions:
            if self.hitbox.colliderect(wall):
                if dy > 0:
                    self.hitbox.bottom = wall.top
                elif dy < 0:
                    self.hitbox.top = wall.bottom

        self.rect.x = self.hitbox.x - 2
        self.rect.y = self.hitbox.y - 10

    def draw(self, surface):
        x, y = self.rect.x, self.rect.y

        pygame.draw.ellipse(surface, (0, 0, 0), (x + 1, y + 15, 12, 3))

        skin = (243, 211, 178)
        hair = (108, 73, 48)
        shirt = (84, 139, 218)
        pants = (66, 61, 76)
        shoe = (40, 35, 40)

        pygame.draw.rect(surface, skin, (x + 4, y + 1, 6, 6))
        pygame.draw.rect(surface, hair, (x + 3, y, 8, 3))
        pygame.draw.rect(surface, hair, (x + 3, y + 1, 1, 3))
        pygame.draw.rect(surface, hair, (x + 10, y + 1, 1, 3))

        pygame.draw.rect(surface, shirt, (x + 3, y + 7, 8, 6))
        pygame.draw.rect(surface, skin, (x + 2, y + 8, 1, 4))
        pygame.draw.rect(surface, skin, (x + 11, y + 8, 1, 4))

        leg1_h = 4 + (1 if self.step else 0)
        leg2_h = 4 + (0 if self.step else 1)
        pygame.draw.rect(surface, pants, (x + 4, y + 13, 2, leg1_h))
        pygame.draw.rect(surface, pants, (x + 8, y + 13, 2, leg2_h))

        pygame.draw.rect(surface, shoe, (x + 4, y + 17, 2, 1))
        pygame.draw.rect(surface, shoe, (x + 8, y + 17, 2, 1))

        if self.direction in ("down", "left", "right"):
            pygame.draw.rect(surface, (25, 25, 25), (x + 5, y + 3, 1, 1))
            pygame.draw.rect(surface, (25, 25, 25), (x + 8, y + 3, 1, 1))