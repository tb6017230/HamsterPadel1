"""All drawing and cached display surfaces."""
import pygame
from settings import (WIDTH, HEIGHT, WHITE, GREEN, TOP, BOTTOM,
                      BACK_WALL_LEFT, BACK_WALL_RIGHT, BOT_BUTTON,
                      DUO_BUTTON, MENU_EXIT_BUTTON, REPLAY_BUTTON,
                      EXIT_BUTTON, MENU_BUTTON, PAUSE_BUTTON)


class Renderer:
    def __init__(self, background, hamsters, acorn_image):
        self.background = background
        self.hamsters = hamsters
        self.acorn = acorn_image
        self.surface = pygame.Surface((WIDTH, HEIGHT)).convert()
        self.veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.scaled_surface = None
        self.scaled_size = None
        self.font = pygame.font.SysFont("arial", 34, bold=True)
        self.small = pygame.font.SysFont("arial", 25, bold=True)
        self.big = pygame.font.SysFont("arial", 58, bold=True)

    def view_rect(self, window_size):
        sw, sh = window_size
        scale = min(sw / WIDTH, sh / HEIGHT)
        return pygame.Rect((sw - WIDTH * scale) / 2,
                          (sh - HEIGHT * scale) / 2,
                          WIDTH * scale, HEIGHT * scale)

    def to_game(self, x, y, window_size):
        view = self.view_rect(window_size)
        return ((x - view.x) * WIDTH / view.w,
                (y - view.y) * HEIGHT / view.h)

    def _button(self, rect, label):
        pygame.draw.rect(self.surface, (246, 240, 215), rect, border_radius=24)
        pygame.draw.rect(self.surface, (95, 105, 48), rect, 5, border_radius=24)
        text = self.font.render(label, True, GREEN)
        self.surface.blit(text, text.get_rect(center=rect.center))

    def draw_hud(self, players, game_mode):
        pygame.draw.rect(self.surface, (38, 53, 25), (650, 38, 236, 92), border_radius=25)
        pygame.draw.rect(self.surface, (202, 184, 125), (650, 38, 236, 92), 4, border_radius=25)
        score = self.big.render(f"{players[0].score} : {players[1].score}", True, WHITE)
        self.surface.blit(score, score.get_rect(center=(768, 84)))
        for i, x0 in enumerate((425, 1033)):
            for n in range(3):
                if n < players[i].lives:
                    self.surface.blit(self.acorn, self.acorn.get_rect(center=(x0 + n * 42, 84)))
        for i, x in enumerate((160, 1010)):
            name = "ИГРОК" if i == 0 or game_mode == "duo" else "БОТ"
            label = self.small.render(f"{name}: {players[i].score}", True, GREEN)
            self.surface.blit(label, (x, 145))

    def draw_court_walls(self):
        # Subtle glass-wall markers make the back-wall rebound area readable.
        wall_color = (170, 225, 235)
        pygame.draw.line(self.surface, wall_color,
                         (BACK_WALL_LEFT, TOP + 10), (BACK_WALL_LEFT, BOTTOM - 10), 4)
        pygame.draw.line(self.surface, wall_color,
                         (BACK_WALL_RIGHT, TOP + 10), (BACK_WALL_RIGHT, BOTTOM - 10), 4)
        pygame.draw.line(self.surface, wall_color,
                         (BACK_WALL_LEFT, TOP), (BACK_WALL_RIGHT, TOP), 2)
        pygame.draw.line(self.surface, wall_color,
                         (BACK_WALL_LEFT, BOTTOM), (BACK_WALL_RIGHT, BOTTOM), 2)

    def draw_pause_button(self):
        pygame.draw.circle(self.surface, (240, 235, 215), (103, 946), 48)
        pygame.draw.circle(self.surface, (120, 125, 75), (103, 946), 48, 3)
        pygame.draw.rect(self.surface, GREEN, (91, 923, 9, 46), border_radius=3)
        pygame.draw.rect(self.surface, GREEN, (108, 923, 9, 46), border_radius=3)

    def draw(self, game, window):
        self.surface.blit(self.background, (0, 0))
        self.draw_court_walls()
        for player in game.players:
            player.draw(self.surface)
        game.bonuses.draw(self.surface, self.acorn)
        game.ball.draw(self.surface)
        self.draw_hud(game.players, game.game_mode)

        if not game.in_menu:
            self.draw_pause_button()
        if game.bonuses.message and pygame.time.get_ticks() < game.bonuses.message_until:
            msg = self.font.render(game.bonuses.message, True, WHITE)
            self.surface.blit(msg, msg.get_rect(center=(768, 230)))

        if game.in_menu:
            self.veil.fill((0, 0, 0, 175))
            self.surface.blit(self.veil, (0, 0))
            title = self.big.render("HAMSTER PADEL", True, WHITE)
            subtitle = self.font.render("ВЫБЕРИ РЕЖИМ ИГРЫ", True, WHITE)
            self.surface.blit(title, title.get_rect(center=(768, 350)))
            self.surface.blit(subtitle, subtitle.get_rect(center=(768, 445)))
            self._button(BOT_BUTTON, "С БОТОМ  [1]")
            self._button(DUO_BUTTON, "С ДРУГОМ  [2]")
            self._button(MENU_EXIT_BUTTON, "ВЫХОД")
            hint = self.small.render("Игрок 1: W / S     Игрок 2: ↑ / ↓", True, WHITE)
            self.surface.blit(hint, hint.get_rect(center=(768, 820)))

        if game.paused and not game.in_menu and not game.game_over:
            self.veil.fill((0, 0, 0, 120))
            self.surface.blit(self.veil, (0, 0))
            text = self.big.render("PAUSED — SPACE / ESC", True, WHITE)
            self.surface.blit(text, text.get_rect(center=(768, 510)))

        if game.game_over:
            self.veil.fill((0, 0, 0, 150))
            self.surface.blit(self.veil, (0, 0))
            text = self.big.render(f"PLAYER {game.winner + 1} WINS!", True, WHITE)
            self.surface.blit(text, text.get_rect(center=(768, 470)))
            self._button(REPLAY_BUTTON, "ЕЩЁ РАЗ")
            self._button(EXIT_BUTTON, "ВЫХОД")
            self._button(MENU_BUTTON, "В МЕНЮ")

        window_size = window.get_size()
        view = self.view_rect(window_size)
        window.fill((0, 0, 0))
        target_size = view.size
        if self.scaled_surface is None or self.scaled_size != target_size:
            self.scaled_surface = pygame.Surface(target_size).convert()
            self.scaled_size = target_size
        pygame.transform.smoothscale(self.surface, target_size, self.scaled_surface)
        window.blit(self.scaled_surface, view.topleft)
