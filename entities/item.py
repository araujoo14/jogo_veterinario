import pygame


class Item:
    def __init__(self, name, x, y, color, label):
        self.name = name
        self.rect = pygame.Rect(x, y, 10, 10)
        self.color = color
        self.label = label
        self.collected = False

    def draw(self, surface):
        if self.collected:
            return

        x, y = self.rect.x, self.rect.y

        pygame.draw.ellipse(surface, (0, 0, 0), (x + 1, y + 8, 8, 2))
        pygame.draw.rect(surface, self.color, (x + 2, y + 2, 6, 6))
        pygame.draw.rect(surface, (255, 255, 255), (x + 4, y + 1, 2, 1))