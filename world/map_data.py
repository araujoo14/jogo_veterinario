import pygame
from settings import (
    TILE_SIZE,
    GRASS_1, GRASS_2, GRASS_3,
    DIRT_1, DIRT_2, PATH_1, PATH_2,
    WATER_1, WATER_2, WOOD_1, WOOD_2, WOOD_3, ROOF_1, ROOF_2
)

MAP = [
    "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
    "TGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGT",
    "TGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGT",
    "TGGGGGPPPPPPPGGGGGGWWWGGGGGGGGGGT",
    "TGGGGGPBBBBPPGGGGGGWWWGGGGGGGGGGT",
    "TGGGGGPBBBBPPGGGGGGWWWGGGGGGGGGGT",
    "TGGGGGPPPPPPPGGGGGGGGGGGGGGGGGGGT",
    "TGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGT",
    "TGGGDDDDGGGGGGGGGGGGGGGGGGGGGGGGT",
    "TGGGDDDDGGGGGGGGGGGGGGGGGGGGGGGGT",
    "TGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGT",
    "TGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGT",
    "TGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGT",
    "TGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGT",
    "TGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGT",
    "TGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGT",
    "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
    "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
]

def tile_rect(col, row):
    return pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)

def get_collision_rects():
    rects = []
    for row_idx, row in enumerate(MAP):
        for col_idx, cell in enumerate(row):
            if cell in ("T", "W", "B"):
                rects.append(tile_rect(col_idx, row_idx))
    return rects

def draw_flower(surface, x, y, color):
    pygame.draw.rect(surface, color, (x, y, 1, 1))
    pygame.draw.rect(surface, (255, 240, 180), (x + 1, y + 1, 1, 1))

def draw_grass(surface, x, y, variant):
    color = [GRASS_1, GRASS_2, GRASS_3][variant % 3]
    pygame.draw.rect(surface, color, (x, y, TILE_SIZE, TILE_SIZE))
    pygame.draw.rect(surface, GRASS_2, (x + 2, y + 4, 2, 5))
    pygame.draw.rect(surface, GRASS_3, (x + 7, y + 10, 1, 4))
    pygame.draw.rect(surface, GRASS_2, (x + 13, y + 6, 1, 5))
    pygame.draw.rect(surface, GRASS_3, (x + 16, y + 12, 1, 3))

    if variant % 7 == 0:
        draw_flower(surface, x + 5, y + 13, (245, 180, 200))
    elif variant % 11 == 0:
        draw_flower(surface, x + 14, y + 5, (240, 220, 140))

def draw_path(surface, x, y):
    pygame.draw.rect(surface, PATH_1, (x, y, TILE_SIZE, TILE_SIZE))
    pygame.draw.rect(surface, PATH_2, (x + 3, y + 4, 4, 2))
    pygame.draw.rect(surface, PATH_2, (x + 12, y + 9, 3, 2))

def draw_dirt(surface, x, y):
    pygame.draw.rect(surface, DIRT_1, (x, y, TILE_SIZE, TILE_SIZE))
    pygame.draw.rect(surface, DIRT_2, (x + 3, y + 5, 4, 2))
    pygame.draw.rect(surface, DIRT_2, (x + 10, y + 12, 3, 2))

def draw_water(surface, x, y):
    pygame.draw.rect(surface, WATER_1, (x, y, TILE_SIZE, TILE_SIZE))
    pygame.draw.rect(surface, WATER_2, (x + 2, y + 5, 12, 2))
    pygame.draw.rect(surface, WATER_2, (x + 7, y + 12, 8, 2))
    pygame.draw.rect(surface, (180, 220, 255), (x + 4, y + 4, 3, 1))
    pygame.draw.rect(surface, (180, 220, 255), (x + 10, y + 10, 2, 1))

def draw_tree_border(surface, x, y):
    pygame.draw.rect(surface, GRASS_2, (x, y, TILE_SIZE, TILE_SIZE))
    pygame.draw.rect(surface, (76, 126, 63), (x + 1, y + 1, 18, 10))
    pygame.draw.rect(surface, (94, 149, 74), (x + 4, y + 3, 12, 6))
    pygame.draw.rect(surface, (104, 69, 45), (x + 8, y + 10, 4, 8))

def draw_barn(surface, x, y):
    pygame.draw.rect(surface, WOOD_1, (x, y, TILE_SIZE, TILE_SIZE))
    pygame.draw.rect(surface, WOOD_2, (x + 1, y + 1, TILE_SIZE - 2, TILE_SIZE - 2))
    pygame.draw.rect(surface, WOOD_3, (x + 4, y + 4, TILE_SIZE - 8, TILE_SIZE - 8))

def draw_world(surface):
    for row_idx, row in enumerate(MAP):
        for col_idx, cell in enumerate(row):
            x = col_idx * TILE_SIZE
            y = row_idx * TILE_SIZE

            if cell == "G":
                draw_grass(surface, x, y, row_idx + col_idx)
            elif cell == "P":
                draw_path(surface, x, y)
            elif cell == "D":
                draw_dirt(surface, x, y)
            elif cell == "W":
                draw_water(surface, x, y)
            elif cell == "T":
                draw_tree_border(surface, x, y)
            elif cell == "B":
                draw_barn(surface, x, y)

    # celeiro
    pygame.draw.rect(surface, WOOD_1, (96, 67, 56, 36))
    pygame.draw.rect(surface, ROOF_1, (90, 58, 68, 12))
    pygame.draw.rect(surface, ROOF_2, (94, 61, 60, 4))
    pygame.draw.rect(surface, WOOD_2, (117, 83, 14, 20))
    pygame.draw.rect(surface, (236, 220, 172), (102, 76, 10, 10))
    pygame.draw.rect(surface, (236, 220, 172), (136, 76, 10, 10))

    # poço
    pygame.draw.rect(surface, (132, 122, 123), (285, 150, 14, 10))
    pygame.draw.rect(surface, (96, 78, 59), (287, 145, 10, 3))
    pygame.draw.rect(surface, (73, 121, 61), (288, 142, 8, 2))

    # caixa de suprimentos
    pygame.draw.rect(surface, (141, 96, 61), (134, 122, 12, 10))
    pygame.draw.rect(surface, (96, 65, 45), (134, 125, 12, 2))

    # placa
    pygame.draw.rect(surface, (96, 65, 45), (59, 116, 2, 9))
    pygame.draw.rect(surface, (204, 183, 127), (55, 110, 10, 7))