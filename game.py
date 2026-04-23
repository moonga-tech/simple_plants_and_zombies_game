from __future__ import annotations
import pygame
import random
from constants import *
from entities import Plant, Zombie, Projectile, Sun, Explosion
from assets import draw_plant, draw_zombie, draw_sun, draw_projectile, draw_explosion
from ui import UI


class Game:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.ui = UI(screen)
        self._init_state()

    # ── state ─────────────────────────────────────────────────────────────────
    def _init_state(self) -> None:
        self.plants:      list[Plant]      = []
        self.zombies:     list[Zombie]     = []
        self.projectiles: list[Projectile] = []
        self.suns:        list[Sun]        = []
        self.explosions:  list[Explosion]  = []
        self.sun_count    = INITIAL_SUN
        self.score        = 0
        self.wave         = 1
        self.game_over    = False
        self.won          = False
        self.total_waves  = 10
        self._last_sun_spawn  = pygame.time.get_ticks()
        self._last_wave_spawn = pygame.time.get_ticks()
        self._wave_spawned    = False
        self._zombies_this_wave: list[Zombie] = []
        self._spawn_wave(self.wave)
        self.ui.deselect()
        self.ui.show_message(f"Wave {self.wave}!", 2000)

    # ── wave spawning ─────────────────────────────────────────────────────────
    def _spawn_wave(self, wave: int) -> None:
        count = 3 + wave * 2
        types = list(ZOMBIE_TYPES.keys())
        weights = [5, 3, 1, 2]
        if wave >= 5:
            weights = [3, 4, 3, 2]

        self._zombies_this_wave.clear()
        for _ in range(count):
            ztype = random.choices(types, weights=weights)[0]
            row   = random.randint(0, GRID_ROWS - 1)
            z = Zombie(ztype, row, wave)
            # stagger entry
            z.x = SCREEN_WIDTH + 50 + random.randint(0, 400)
            self._zombies_this_wave.append(z)

        self.zombies.extend(self._zombies_this_wave)
        self._wave_spawned = True

    # ── grid helpers ──────────────────────────────────────────────────────────
    def _pixel_to_grid(self, pos: tuple[int, int]) -> tuple[int, int] | None:
        x, y = pos
        col = (x - GRID_OFFSET_X) // CELL_SIZE
        row = (y - GRID_OFFSET_Y) // CELL_SIZE
        if 0 <= col < GRID_COLS and 0 <= row < GRID_ROWS:
            return col, row
        return None

    def _plant_at(self, col: int, row: int) -> Plant | None:
        return next((p for p in self.plants if p.col == col and p.row == row), None)

    # ── sun spawning ──────────────────────────────────────────────────────────
    def _try_spawn_sky_sun(self, now: int) -> None:
        if now - self._last_sun_spawn >= SUN_SPAWN_INTERVAL:
            self._last_sun_spawn = now
            x = random.randint(GRID_OFFSET_X, GRID_OFFSET_X + GRID_COLS * CELL_SIZE)
            target_y = random.randint(GRID_OFFSET_Y + 20, GRID_OFFSET_Y + GRID_ROWS * CELL_SIZE - 20)
            self.suns.append(Sun(x, PANEL_HEIGHT + 10, target_y))

    # ── plant actions ─────────────────────────────────────────────────────────
    def _update_plants(self, now: int) -> None:
        for plant in self.plants:
            if not plant.alive:
                continue

            # sunflower sun production
            sun = plant.produce_sun(now)
            if sun:
                self.suns.append(sun)

            # shooting — only if zombie in same row
            if plant.shoot_interval > 0:
                row_has_zombie = any(
                    z.alive and z.row == plant.row and z.x > plant.x
                    for z in self.zombies
                )
                if row_has_zombie:
                    proj = plant.shoot(now)
                    if proj:
                        self.projectiles.append(proj)

            # cherrybomb — explode immediately on placement (handled in place_plant)

    # ── cherrybomb ────────────────────────────────────────────────────────────
    def _cherrybomb_explode(self, plant: Plant) -> None:
        cx, cy = plant.center
        self.explosions.append(Explosion(cx, cy))
        for z in self.zombies:
            if not z.alive:
                continue
            zx, zy = int(z.x), int(z.y)
            if abs(zx - cx) <= CELL_SIZE * 1.5 and abs(zy - cy) <= CELL_SIZE * 1.5:
                z.take_hit(PLANTS["Cherrybomb"]["damage"])
        plant.hp = 0  # destroy after exploding

    # ── collisions ────────────────────────────────────────────────────────────
    def _update_projectiles(self) -> None:
        for proj in self.projectiles:
            proj.update()
            if proj.x > SCREEN_WIDTH:
                proj.active = False
                continue
            for z in self.zombies:
                if z.alive and proj.rect.colliderect(z.rect):
                    z.take_hit(proj.damage, proj.frozen)
                    proj.active = False
                    break

        self.projectiles = [p for p in self.projectiles if p.active]

    def _update_zombies(self, now: int) -> None:
        for z in self.zombies:
            if not z.alive:
                self.score += z.score_value
                continue

            # check collision with plants
            if z.target_plant is None or not z.target_plant.alive:
                z.target_plant = None
                for plant in self.plants:
                    if plant.alive and plant.row == z.row:
                        plant_right = plant.x + CELL_SIZE
                        if z.x <= plant_right and z.x >= plant.x - 10:
                            z.target_plant = plant
                            break

            z.update(now)

            # zombie reached left edge → game over
            if z.x < GRID_OFFSET_X - 20:
                self.game_over = True
                self.won = False

        self.zombies = [z for z in self.zombies if z.alive]

    # ── wave progression ──────────────────────────────────────────────────────
    def _check_wave_clear(self, now: int) -> None:
        if self.zombies:
            return
        if self.wave >= self.total_waves:
            self.game_over = True
            self.won = True
            return
        if now - self._last_wave_spawn >= WAVE_INTERVAL:
            self.wave += 1
            self._last_wave_spawn = now
            self._spawn_wave(self.wave)
            self.ui.show_message(f"Wave {self.wave}!", 2000)

    # ── plant placement ───────────────────────────────────────────────────────
    def place_plant(self, col: int, row: int) -> None:
        name = self.ui.selected_plant
        if not name:
            return
        if self._plant_at(col, row):
            self.ui.show_message("Cell occupied!", 1000)
            return
        cost = PLANTS[name]["cost"]
        if self.sun_count < cost:
            self.ui.show_message("Not enough sun!", 1000)
            return

        self.sun_count -= cost
        plant = Plant(name, col, row)
        self.plants.append(plant)
        self.ui.deselect()

        if name == "Cherrybomb":
            self._cherrybomb_explode(plant)

    # ── cooldown ratios for UI ────────────────────────────────────────────────
    def _cooldown_ratios(self) -> dict[str, float]:
        # simple: show 0 (ready) always — can extend with per-plant cooldowns
        return {name: 0.0 for name in PLANT_NAMES}

    # ── drawing ───────────────────────────────────────────────────────────────
    def _draw_background(self) -> None:
        self.screen.fill(SKY_BLUE)
        # lawn rows
        for row in range(GRID_ROWS):
            color = LAWN_GREEN if row % 2 == 0 else (100, 220, 0)
            y = GRID_OFFSET_Y + row * CELL_SIZE
            pygame.draw.rect(self.screen, color,
                             (GRID_OFFSET_X, y, GRID_COLS * CELL_SIZE, CELL_SIZE))
        # grid lines
        for col in range(GRID_COLS + 1):
            x = GRID_OFFSET_X + col * CELL_SIZE
            pygame.draw.line(self.screen, (0, 180, 0),
                             (x, GRID_OFFSET_Y),
                             (x, GRID_OFFSET_Y + GRID_ROWS * CELL_SIZE), 1)
        for row in range(GRID_ROWS + 1):
            y = GRID_OFFSET_Y + row * CELL_SIZE
            pygame.draw.line(self.screen, (0, 180, 0),
                             (GRID_OFFSET_X, y),
                             (GRID_OFFSET_X + GRID_COLS * CELL_SIZE, y), 1)
        # left sidebar
        pygame.draw.rect(self.screen, BROWN,
                         (0, GRID_OFFSET_Y, GRID_OFFSET_X, GRID_ROWS * CELL_SIZE))

    def _draw_entities(self) -> None:
        for plant in self.plants:
            if plant.alive:
                draw_plant(self.screen, plant.name, plant.x, plant.y, plant.hp_ratio)
                # hp bar
                bar_w = CELL_SIZE - 10
                pygame.draw.rect(self.screen, DARK_GRAY,
                                 (plant.x + 5, plant.y + 92, bar_w, 5))
                pygame.draw.rect(self.screen, GREEN,
                                 (plant.x + 5, plant.y + 92,
                                  int(bar_w * plant.hp_ratio), 5))

        for z in self.zombies:
            if z.alive:
                frozen_tint = z.frozen_timer > 0
                draw_zombie(self.screen, z.ztype, z.x, z.y, z.hp_ratio)
                if frozen_tint:
                    surf = pygame.Surface((40, 80), pygame.SRCALPHA)
                    surf.fill((100, 180, 255, 80))
                    self.screen.blit(surf, (int(z.x) - 20, int(z.y) - 60))

        for proj in self.projectiles:
            draw_projectile(self.screen, proj.color, proj.x, proj.y)

        for sun in self.suns:
            if not sun.collected:
                draw_sun(self.screen, int(sun.x), int(sun.y))

        for exp in self.explosions:
            draw_explosion(self.screen, exp.x, exp.y, exp.progress)

    # ── hover highlight ───────────────────────────────────────────────────────
    def _draw_hover(self) -> None:
        if not self.ui.selected_plant:
            return
        mouse = pygame.mouse.get_pos()
        cell = self._pixel_to_grid(mouse)
        if cell:
            self.ui.draw_hover_cell(*cell)

    # ── main loop ─────────────────────────────────────────────────────────────
    def run(self) -> None:
        running = True
        while running:
            now = pygame.time.get_ticks()
            self.clock.tick(FPS)

            # ── events ────────────────────────────────────────────────────────
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        running = False
                    elif event.key == pygame.K_r:
                        self._init_state()
                    elif event.key == pygame.K_ESCAPE:
                        self.ui.deselect()

                elif event.type == pygame.MOUSEBUTTONDOWN and not self.game_over:
                    pos = event.pos

                    if event.button == 1:
                        # check sun collection first
                        collected = False
                        for sun in self.suns:
                            if not sun.collected and sun.rect.collidepoint(pos):
                                sun.collected = True
                                self.sun_count += SUN_VALUE
                                collected = True
                                break

                        if not collected:
                            # check UI card click
                            clicked_card = self.ui.handle_click(pos, self.sun_count)
                            if not clicked_card:
                                # place plant on grid
                                cell = self._pixel_to_grid(pos)
                                if cell:
                                    self.place_plant(*cell)

                    elif event.button == 3:
                        self.ui.deselect()

            # ── update ────────────────────────────────────────────────────────
            if not self.game_over:
                self._try_spawn_sky_sun(now)
                self._update_plants(now)
                self._update_projectiles()
                self._update_zombies(now)
                self._check_wave_clear(now)
                self.suns = [s for s in self.suns if not s.expired and not s.collected]
                self.explosions = [e for e in self.explosions if not e.done]
                self.plants = [p for p in self.plants if p.alive]

            # ── draw ──────────────────────────────────────────────────────────
            self._draw_background()
            self._draw_entities()
            self._draw_hover()
            self.ui.draw(self.sun_count, self.wave, self.score, self._cooldown_ratios())

            if self.game_over:
                self.ui.draw_game_over(self.won, self.score)

            pygame.display.flip()
