import pygame
import math
from constants import *


def draw_sunflower(surface: pygame.Surface, x: int, y: int, hp_ratio: float) -> None:
    cx, cy = x + 50, y + 50
    petal_color = (255, 200, 0) if hp_ratio > 0.5 else ORANGE
    for angle in range(0, 360, 45):
        rad = math.radians(angle)
        px = int(cx + 22 * math.cos(rad))
        py = int(cy + 22 * math.sin(rad))
        pygame.draw.circle(surface, petal_color, (px, py), 10)
    pygame.draw.circle(surface, BROWN, (cx, cy), 14)
    pygame.draw.circle(surface, (50, 30, 0), (cx, cy), 10)
    pygame.draw.line(surface, DARK_GREEN, (cx, cy + 14), (cx, y + 95), 4)


def draw_peashooter(surface: pygame.Surface, x: int, y: int, hp_ratio: float) -> None:
    cx, cy = x + 50, y + 55
    color = GREEN if hp_ratio > 0.5 else (180, 100, 0)
    pygame.draw.ellipse(surface, color, (cx - 18, cy - 22, 36, 44))
    pygame.draw.circle(surface, DARK_GREEN, (cx, cy - 10), 20)
    pygame.draw.rect(surface, DARK_GREEN, (cx, cy - 8, 28, 10), border_radius=4)
    pygame.draw.circle(surface, LAWN_GREEN, (cx - 5, cy - 15), 6)


def draw_wallnut(surface: pygame.Surface, x: int, y: int, hp_ratio: float) -> None:
    cx, cy = x + 50, y + 55
    if hp_ratio > 0.66:
        color = (210, 160, 80)
    elif hp_ratio > 0.33:
        color = (170, 110, 50)
    else:
        color = (120, 70, 30)
    pygame.draw.ellipse(surface, color, (cx - 24, cy - 28, 48, 56))
    pygame.draw.ellipse(surface, (90, 50, 10), (cx - 24, cy - 28, 48, 56), 2)
    if hp_ratio < 0.66:
        pygame.draw.line(surface, (90, 50, 10), (cx - 10, cy - 10), (cx + 5, cy + 5), 2)
    if hp_ratio < 0.33:
        pygame.draw.line(surface, (90, 50, 10), (cx + 8, cy - 15), (cx - 5, cy + 8), 2)


def draw_snowpea(surface: pygame.Surface, x: int, y: int, hp_ratio: float) -> None:
    cx, cy = x + 50, y + 55
    color = (100, 180, 255) if hp_ratio > 0.5 else BLUE
    pygame.draw.ellipse(surface, color, (cx - 18, cy - 22, 36, 44))
    pygame.draw.circle(surface, BLUE, (cx, cy - 10), 20)
    pygame.draw.rect(surface, (0, 100, 200), (cx, cy - 8, 28, 10), border_radius=4)
    pygame.draw.circle(surface, (200, 230, 255), (cx - 5, cy - 15), 6)


def draw_cherrybomb(surface: pygame.Surface, x: int, y: int, hp_ratio: float) -> None:
    cx, cy = x + 50, y + 55
    pygame.draw.circle(surface, RED, (cx - 10, cy), 18)
    pygame.draw.circle(surface, (180, 0, 0), (cx + 10, cy), 18)
    pygame.draw.line(surface, DARK_GREEN, (cx, cy - 18), (cx + 5, cy - 30), 3)
    pygame.draw.circle(surface, YELLOW, (cx - 10, cy), 6)
    pygame.draw.circle(surface, YELLOW, (cx + 10, cy), 6)


PLANT_DRAW_FUNCS = {
    "Sunflower":  draw_sunflower,
    "Peashooter": draw_peashooter,
    "Wallnut":    draw_wallnut,
    "Snowpea":    draw_snowpea,
    "Cherrybomb": draw_cherrybomb,
}


def draw_plant(surface: pygame.Surface, name: str, x: int, y: int, hp_ratio: float) -> None:
    fn = PLANT_DRAW_FUNCS.get(name)
    if fn:
        fn(surface, x, y, hp_ratio)


def draw_zombie(surface: pygame.Surface, ztype: str, x: int, y: int, hp_ratio: float) -> None:
    color = ZOMBIE_TYPES[ztype]["color"]
    cx, cy = int(x), int(y)
    # body
    pygame.draw.rect(surface, color, (cx - 15, cy - 20, 30, 40), border_radius=4)
    # head
    pygame.draw.circle(surface, color, (cx, cy - 32), 18)
    # eyes
    pygame.draw.circle(surface, RED, (cx - 6, cy - 35), 4)
    pygame.draw.circle(surface, RED, (cx + 6, cy - 35), 4)
    pygame.draw.circle(surface, BLACK, (cx - 6, cy - 35), 2)
    pygame.draw.circle(surface, BLACK, (cx + 6, cy - 35), 2)
    # hat accessory
    if ztype == "Cone":
        points = [(cx, cy - 62), (cx - 12, cy - 50), (cx + 12, cy - 50)]
        pygame.draw.polygon(surface, ORANGE, points)
    elif ztype == "Bucket":
        pygame.draw.rect(surface, GRAY, (cx - 14, cy - 52, 28, 18), border_radius=3)
    elif ztype == "Flag":
        pygame.draw.line(surface, DARK_GRAY, (cx + 14, cy - 50), (cx + 14, cy - 20), 3)
        pygame.draw.polygon(surface, RED, [(cx + 14, cy - 50), (cx + 28, cy - 44), (cx + 14, cy - 38)])
    # arms
    pygame.draw.line(surface, color, (cx - 15, cy - 10), (cx - 28, cy + 5), 5)
    pygame.draw.line(surface, color, (cx + 15, cy - 10), (cx + 28, cy + 5), 5)
    # hp bar
    bar_w = 36
    pygame.draw.rect(surface, DARK_GRAY, (cx - 18, cy - 72, bar_w, 6))
    pygame.draw.rect(surface, RED, (cx - 18, cy - 72, int(bar_w * hp_ratio), 6))


def draw_sun(surface: pygame.Surface, x: int, y: int, radius: int = 18) -> None:
    pygame.draw.circle(surface, YELLOW, (x, y), radius)
    pygame.draw.circle(surface, ORANGE, (x, y), radius, 2)
    for angle in range(0, 360, 45):
        rad = math.radians(angle)
        x1 = int(x + (radius + 2) * math.cos(rad))
        y1 = int(y + (radius + 2) * math.sin(rad))
        x2 = int(x + (radius + 8) * math.cos(rad))
        y2 = int(y + (radius + 8) * math.sin(rad))
        pygame.draw.line(surface, ORANGE, (x1, y1), (x2, y2), 2)


def draw_projectile(surface: pygame.Surface, color: tuple, x: int, y: int) -> None:
    pygame.draw.circle(surface, color, (int(x), int(y)), 7)
    pygame.draw.circle(surface, WHITE, (int(x) - 2, int(y) - 2), 2)


def draw_explosion(surface: pygame.Surface, x: int, y: int, progress: float) -> None:
    """progress: 0.0 → 1.0"""
    radius = int(80 * progress)
    alpha_surf = pygame.Surface((radius * 2 + 4, radius * 2 + 4), pygame.SRCALPHA)
    alpha = int(255 * (1 - progress))
    pygame.draw.circle(alpha_surf, (*ORANGE, alpha), (radius + 2, radius + 2), radius)
    pygame.draw.circle(alpha_surf, (*YELLOW, alpha // 2), (radius + 2, radius + 2), max(1, radius - 10))
    surface.blit(alpha_surf, (x - radius - 2, y - radius - 2))
