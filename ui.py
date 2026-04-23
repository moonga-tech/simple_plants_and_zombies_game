from __future__ import annotations
import pygame
from constants import *
from assets import draw_plant, draw_sun


class UI:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.font_lg = pygame.font.SysFont("segoeui", 28, bold=True)
        self.font_md = pygame.font.SysFont("segoeui", 20)
        self.font_sm = pygame.font.SysFont("segoeui", 15)
        self.selected_plant: str | None = None
        self._card_rects: dict[str, pygame.Rect] = {}
        self._message: str = ""
        self._message_timer: int = 0

    # ── card layout ──────────────────────────────────────────────────────────
    def _card_rect(self, index: int) -> pygame.Rect:
        x = 10 + index * (CARD_WIDTH + 8)
        y = 5
        return pygame.Rect(x, y, CARD_WIDTH, CARD_HEIGHT)

    # ── public ───────────────────────────────────────────────────────────────
    def show_message(self, text: str, duration: int = 2500) -> None:
        self._message = text
        self._message_timer = pygame.time.get_ticks() + duration

    def draw(self, sun: int, wave: int, score: int, cooldowns: dict[str, float]) -> None:
        self._draw_panel(sun, wave, score, cooldowns)
        self._draw_message()

    def _draw_panel(self, sun: int, wave: int, score: int, cooldowns: dict[str, float]) -> None:
        panel = pygame.Surface((SCREEN_WIDTH, PANEL_HEIGHT), pygame.SRCALPHA)
        panel.fill((30, 80, 20, 210))
        self.screen.blit(panel, (0, 0))

        # sun counter
        draw_sun(self.screen, 20, PANEL_HEIGHT // 2 + 5)
        sun_text = self.font_lg.render(str(sun), True, YELLOW)
        self.screen.blit(sun_text, (42, PANEL_HEIGHT // 2 - 14))

        # plant cards
        self._card_rects.clear()
        for i, name in enumerate(PLANT_NAMES):
            rect = self._card_rect(i)
            rect.x += 80          # offset past sun counter
            self._card_rects[name] = rect
            self._draw_card(name, rect, sun, cooldowns.get(name, 0.0))

        # wave & score (right side)
        wave_surf = self.font_md.render(f"Wave {wave}", True, WHITE)
        score_surf = self.font_md.render(f"Score: {score}", True, WHITE)
        self.screen.blit(wave_surf,  (SCREEN_WIDTH - 160, 10))
        self.screen.blit(score_surf, (SCREEN_WIDTH - 160, 36))

    def _draw_card(self, name: str, rect: pygame.Rect, sun: int, cooldown: float) -> None:
        cfg = PLANTS[name]
        affordable = sun >= cfg["cost"]
        selected = self.selected_plant == name

        bg_color = (60, 120, 40) if affordable else (80, 60, 60)
        border_color = YELLOW if selected else (WHITE if affordable else DARK_GRAY)

        pygame.draw.rect(self.screen, bg_color, rect, border_radius=6)
        pygame.draw.rect(self.screen, border_color, rect, 2, border_radius=6)

        # mini plant preview (scaled-down area)
        preview_surf = pygame.Surface((100, 100), pygame.SRCALPHA)
        draw_plant(preview_surf, name, 0, 0, 1.0)
        scaled = pygame.transform.scale(preview_surf, (CARD_WIDTH - 4, 54))
        self.screen.blit(scaled, (rect.x + 2, rect.y + 2))

        # cost
        cost_surf = self.font_sm.render(str(cfg["cost"]), True, YELLOW if affordable else GRAY)
        self.screen.blit(cost_surf, (rect.x + 4, rect.y + CARD_HEIGHT - 18))

        # name
        name_surf = self.font_sm.render(name[:8], True, WHITE)
        self.screen.blit(name_surf, (rect.x + 2, rect.y + 58))

        # cooldown overlay
        if cooldown > 0:
            overlay = pygame.Surface((rect.width, int(rect.height * cooldown)), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 140))
            self.screen.blit(overlay, (rect.x, rect.y))

    def _draw_message(self) -> None:
        if self._message and pygame.time.get_ticks() < self._message_timer:
            surf = self.font_lg.render(self._message, True, YELLOW)
            x = (SCREEN_WIDTH - surf.get_width()) // 2
            self.screen.blit(surf, (x, SCREEN_HEIGHT // 2 - 40))

    # ── input ─────────────────────────────────────────────────────────────────
    def handle_click(self, pos: tuple[int, int], sun: int) -> str | None:
        """Returns plant name if a card was clicked and affordable, else None."""
        for name, rect in self._card_rects.items():
            if rect.collidepoint(pos):
                if sun >= PLANTS[name]["cost"]:
                    if self.selected_plant == name:
                        self.selected_plant = None
                    else:
                        self.selected_plant = name
                else:
                    self.show_message("Not enough sun!", 1200)
                return name
        return None

    def deselect(self) -> None:
        self.selected_plant = None

    def draw_hover_cell(self, col: int, row: int) -> None:
        x = GRID_OFFSET_X + col * CELL_SIZE
        y = GRID_OFFSET_Y + row * CELL_SIZE
        surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        surf.fill((255, 255, 255, 40))
        pygame.draw.rect(surf, (255, 255, 255, 100), surf.get_rect(), 2)
        self.screen.blit(surf, (x, y))

    def draw_game_over(self, won: bool, score: int) -> None:
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))

        title = "🌻 YOU WIN! 🌻" if won else "💀 GAME OVER 💀"
        color = YELLOW if won else RED
        title_surf = pygame.font.SysFont("segoeui", 64, bold=True).render(title, True, color)
        score_surf = self.font_lg.render(f"Final Score: {score}", True, WHITE)
        hint_surf  = self.font_md.render("Press R to restart  |  Q to quit", True, GRAY)

        cx = SCREEN_WIDTH // 2
        self.screen.blit(title_surf,  (cx - title_surf.get_width() // 2,  200))
        self.screen.blit(score_surf,  (cx - score_surf.get_width() // 2,  290))
        self.screen.blit(hint_surf,   (cx - hint_surf.get_width() // 2,   340))
