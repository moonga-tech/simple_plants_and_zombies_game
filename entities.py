from __future__ import annotations
import pygame
import random
from constants import *


class Sun:
    def __init__(self, x: float, y: float, target_y: float, from_plant: bool = False) -> None:
        self.x = x
        self.y = y
        self.target_y = target_y
        self.from_plant = from_plant
        self.radius = 18
        self.spawn_time = pygame.time.get_ticks()
        self.collected = False

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(self.x - self.radius, self.y - self.radius,
                           self.radius * 2, self.radius * 2)

    def update(self) -> None:
        if self.y < self.target_y:
            self.y += SUN_FALL_SPEED

    @property
    def expired(self) -> bool:
        return pygame.time.get_ticks() - self.spawn_time > SUN_LIFETIME


class Projectile:
    def __init__(self, x: float, y: float, damage: int, frozen: bool = False) -> None:
        self.x = x
        self.y = y
        self.damage = damage
        self.frozen = frozen
        self.color = BLUE if frozen else LAWN_GREEN
        self.active = True

    def update(self) -> None:
        self.x += PROJECTILE_SPEED

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(self.x - 7, self.y - 7, 14, 14)


class Plant:
    def __init__(self, name: str, col: int, row: int) -> None:
        self.name = name
        self.col = col
        self.row = row
        cfg = PLANTS[name]
        self.max_hp: int = cfg["hp"]
        self.hp: int = cfg["hp"]
        self.damage: int = cfg["damage"]
        self.shoot_interval: int = cfg["shoot_interval"]
        self.sun_production: int = cfg["sun_production"]
        self.sun_interval: int = cfg["sun_interval"]
        self._last_shot = pygame.time.get_ticks()
        self._last_sun = pygame.time.get_ticks()
        self.exploded = False  # for cherrybomb

    @property
    def x(self) -> int:
        return GRID_OFFSET_X + self.col * CELL_SIZE

    @property
    def y(self) -> int:
        return GRID_OFFSET_Y + self.row * CELL_SIZE

    @property
    def center(self) -> tuple[int, int]:
        return self.x + 50, self.y + 50

    @property
    def hp_ratio(self) -> float:
        return max(0.0, self.hp / self.max_hp)

    @property
    def alive(self) -> bool:
        return self.hp > 0

    def can_shoot(self, now: int) -> bool:
        return (self.shoot_interval > 0
                and now - self._last_shot >= self.shoot_interval)

    def shoot(self, now: int) -> Projectile | None:
        if self.can_shoot(now):
            self._last_shot = now
            frozen = self.name == "Snowpea"
            return Projectile(self.x + 78, self.y + 45, self.damage, frozen)
        return None

    def can_produce_sun(self, now: int) -> bool:
        return (self.sun_production > 0
                and now - self._last_sun >= self.sun_interval)

    def produce_sun(self, now: int) -> Sun | None:
        if self.can_produce_sun(now):
            self._last_sun = now
            return Sun(self.x + 50, self.y + 20, self.y + 50, from_plant=True)
        return None


class Zombie:
    def __init__(self, ztype: str, row: int, wave: int = 1) -> None:
        self.ztype = ztype
        self.row = row
        cfg = ZOMBIE_TYPES[ztype]
        hp_scale = 1 + (wave - 1) * 0.2
        self.max_hp = int(cfg["hp"] * hp_scale)
        self.hp = self.max_hp
        self.speed: float = cfg["speed"]
        self.damage: int = cfg["damage"]
        self.attack_interval: int = cfg["attack_interval"]
        self.score_value: int = cfg["score"]
        self.x: float = float(SCREEN_WIDTH + 50)
        self.frozen_timer: int = 0
        self._last_attack = pygame.time.get_ticks()
        self.target_plant: Plant | None = None

    @property
    def y(self) -> float:
        return GRID_OFFSET_Y + self.row * CELL_SIZE + 65

    @property
    def hp_ratio(self) -> float:
        return max(0.0, self.hp / self.max_hp)

    @property
    def alive(self) -> bool:
        return self.hp > 0

    @property
    def effective_speed(self) -> float:
        if self.frozen_timer > 0:
            return self.speed * 0.4
        return self.speed

    def update(self, now: int) -> None:
        if self.frozen_timer > 0:
            self.frozen_timer = max(0, self.frozen_timer - 16)

        if self.target_plant and self.target_plant.alive:
            if now - self._last_attack >= self.attack_interval:
                self._last_attack = now
                self.target_plant.hp -= self.damage
        else:
            self.target_plant = None
            self.x -= self.effective_speed

    def take_hit(self, damage: int, frozen: bool = False) -> None:
        self.hp -= damage
        if frozen:
            self.frozen_timer = 3000

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x) - 20, int(self.y) - 60, 40, 80)


class Explosion:
    def __init__(self, x: int, y: int, duration: int = 600) -> None:
        self.x = x
        self.y = y
        self.duration = duration
        self.start = pygame.time.get_ticks()

    @property
    def progress(self) -> float:
        return min(1.0, (pygame.time.get_ticks() - self.start) / self.duration)

    @property
    def done(self) -> bool:
        return self.progress >= 1.0
