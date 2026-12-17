"""Main game controller and event/update loop."""
import os
import pygame

from settings import (WIDTH, HEIGHT, FPS, TOP, BOTTOM, BACK_WALL_LEFT,
                      BACK_WALL_RIGHT, BOT_BUTTON, DUO_BUTTON,
                      MENU_EXIT_BUTTON, REPLAY_BUTTON, EXIT_BUTTON,
                      MENU_BUTTON, PAUSE_BUTTON)
from court import Court
from ball import Ball
from player import Player
from bot import Bot
from bonus import BonusManager
from renderer import Renderer


class Game:
    def __init__(self):
        pygame.init()
        self.root = os.path.dirname(os.path.abspath(__file__))
        info = pygame.display.Info()
        scale = min(1, info.current_w * 0.9 / WIDTH,
                    info.current_h * 0.85 / HEIGHT)
        self.window = pygame.display.set_mode(
            (int(WIDTH * scale), int(HEIGHT * scale)), pygame.RESIZABLE)
        pygame.display.set_caption("Hamster Padel")
        self.clock = pygame.time.Clock()

        background = pygame.image.load(os.path.join(self.root, "court_background.png")).convert()
        left_hamster = pygame.image.load(os.path.join(self.root, "hamster_left.png")).convert_alpha()
        right_hamster = pygame.image.load(os.path.join(self.root, "hamster_right.png")).convert_alpha()
        acorn = pygame.image.load(os.path.join(self.root, "acorn.png")).convert_alpha()
        self.acorn = pygame.transform.smoothscale(
            acorn, (acorn.get_width() * 44 // 96, 44))

        self.players = [
            Player(0, left_hamster, (233, 88)),
            Player(1, right_hamster, (78, 84)),
        ]
        self.court = Court()
        self.ball = Ball()
        self.bonuses = BonusManager()
        self.bot = Bot(self.players[1], self.court)
        self.renderer = Renderer(background, [left_hamster, right_hamster], self.acorn)

        self.running = True
        self.in_menu = True
        self.game_mode = None
        self.paused = False
        self.game_over = False
        self.winner = None
        # Pointer id -> player index. Bot's paddle is never assigned a pointer.
        self.pointers = {}

    def restart(self):
        for player in self.players:
            player.reset()
        self.game_over = False
        self.winner = None
        self.paused = False
        self.bonuses.reset()
        self.pointers.clear()
        self.ball.reset()
        self.bot.reaction_timer = 0.0
        self.bot.aim_error = 0.0

    def choose_mode(self, mode):
        self.game_mode = mode
        self.in_menu = False
        self.restart()

    def return_to_menu(self):
        self.in_menu = True
        self.game_over = False
        self.paused = False
        self.pointers.clear()

    def _pointer_player(self, x):
        player_index = 0 if x < WIDTH / 2 else 1
        if self.game_mode == "bot" and player_index == 1:
            return None
        return player_index

    def _drag(self, pointer_id, x, y):
        if pointer_id not in self.pointers or self.paused or self.game_over or self.in_menu:
            return
        player_index = self.pointers[pointer_id]
        if self.game_mode == "bot" and player_index == 1:
            return
        self.players[player_index].move_to(y)

    def _handle_game_click(self, position):
        if self.game_over:
            if REPLAY_BUTTON.collidepoint(position):
                self.restart()
            elif EXIT_BUTTON.collidepoint(position):
                self.running = False
            elif MENU_BUTTON.collidepoint(position):
                self.return_to_menu()
            return
        if PAUSE_BUTTON.collidepoint(position):
            self.paused = not self.paused
            return
        player_index = self._pointer_player(position[0])
        if player_index is not None:
            self.pointers["mouse"] = player_index
            self._drag("mouse", *position)

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return

        if event.type == pygame.KEYDOWN:
            if self.in_menu:
                if event.key == pygame.K_1:
                    self.choose_mode("bot")
                elif event.key == pygame.K_2:
                    self.choose_mode("duo")
                elif event.key == pygame.K_ESCAPE:
                    self.running = False
            else:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_SPACE:
                    if not self.game_over:
                        self.paused = not self.paused
                elif event.key == pygame.K_r and self.game_over:
                    self.restart()
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not getattr(event, "touch", False):
            position = self.renderer.to_game(*event.pos, self.window.get_size())
            if self.in_menu:
                if BOT_BUTTON.collidepoint(position):
                    self.choose_mode("bot")
                elif DUO_BUTTON.collidepoint(position):
                    self.choose_mode("duo")
                elif MENU_EXIT_BUTTON.collidepoint(position):
                    self.running = False
            else:
                self._handle_game_click(position)
            return

        if event.type == pygame.MOUSEMOTION and not getattr(event, "touch", False):
            position = self.renderer.to_game(*event.pos, self.window.get_size())
            self._drag("mouse", *position)
            return

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.pointers.pop("mouse", None)
            return

        if event.type in (pygame.FINGERDOWN, pygame.FINGERMOTION):
            sw, sh = self.window.get_size()
            position = self.renderer.to_game(event.x * sw, event.y * sh, (sw, sh))
            if event.type == pygame.FINGERDOWN:
                if self.in_menu:
                    if BOT_BUTTON.collidepoint(position):
                        self.choose_mode("bot")
                    elif DUO_BUTTON.collidepoint(position):
                        self.choose_mode("duo")
                    elif MENU_EXIT_BUTTON.collidepoint(position):
                        self.running = False
                    return
                if self.game_over:
                    self._handle_game_click(position)
                    return
                if PAUSE_BUTTON.collidepoint(position):
                    self.paused = not self.paused
                    return
                player_index = self._pointer_player(position[0])
                if player_index is None:
                    return
                self.pointers[event.finger_id] = player_index
            self._drag(event.finger_id, *position)
            return

        if event.type == pygame.FINGERUP:
            self.pointers.pop(event.finger_id, None)

    def _move_players(self, dt):
        keys = pygame.key.get_pressed()
        move_speed = 560
        if keys[pygame.K_w]:
            self.players[0].move_by(-move_speed * dt)
        if keys[pygame.K_s]:
            self.players[0].move_by(move_speed * dt)

        if self.game_mode == "duo":
            if keys[pygame.K_UP]:
                self.players[1].move_by(-move_speed * dt)
            if keys[pygame.K_DOWN]:
                self.players[1].move_by(move_speed * dt)
        else:
            self.bot.update(self.ball, dt)

    def _award_point(self, missed_side):
        scorer = 1 - missed_side
        self.players[scorer].score += 1
        missed_player = self.players[missed_side]
        # A shield protects a life, but the opponent still earns the point.
        if missed_player.shield:
            missed_player.shield = False
        else:
            missed_player.lives -= 1

        serve_direction = 1 if missed_side == 0 else -1
        self.ball.reset(serve_direction)
        self.check_winner()

    def _update_ball(self, dt):
        self.ball.update(dt, self.bonuses.slow_multiplier)
        self.ball.bounce_side_wall(self.court.top, self.court.bottom)

        # Paddle contact is checked before a miss is recorded.
        for player in self.players:
            moving_toward_player = ((player.index == 0 and self.ball.velocity.x < 0) or
                                    (player.index == 1 and self.ball.velocity.x > 0))
            returning_from_back_wall = (self.ball.missed_side == player.index and
                                        self.ball.wall_bounced and
                                        ((player.index == 0 and self.ball.velocity.x > 0) or
                                         (player.index == 1 and self.ball.velocity.x < 0)))
            moving_toward_player = moving_toward_player or returning_from_back_wall
            hitbox = player.rect.inflate(self.ball.radius * 2, self.ball.radius * 2)
            if moving_toward_player and hitbox.collidepoint(
                    int(self.ball.position.x), int(self.ball.position.y)):
                self.ball.hit_paddle(player)
                break

        # If the ball passes a paddle, it may rebound from the back glass once.
        if self.ball.missed_side is None:
            left_player, right_player = self.players
            if (self.ball.velocity.x < 0 and
                    self.ball.position.x < left_player.rect.left - self.ball.radius):
                self.ball.missed_side = 0
            elif (self.ball.velocity.x > 0 and
                  self.ball.position.x > right_player.rect.right + self.ball.radius):
                self.ball.missed_side = 1

        self.ball.bounce_back_wall(self.court.left_back_wall,
                                   self.court.right_back_wall)

        if self.ball.wall_bounced and self.ball.missed_side is not None:
            side = self.ball.missed_side
            if side == 0 and self.ball.velocity.x > 0:
                if self.ball.position.x > self.players[0].rect.right + self.ball.radius:
                    self._award_point(0)
            elif side == 1 and self.ball.velocity.x < 0:
                if self.ball.position.x < self.players[1].rect.left - self.ball.radius:
                    self._award_point(1)

    def check_winner(self):
        if min(player.lives for player in self.players) <= 0:
            self.game_over = True
            self.winner = 0 if self.players[1].lives <= 0 else 1
            self.pointers.clear()

    def update(self, dt):
        if self.in_menu or self.paused or self.game_over:
            return
        self._move_players(dt)
        self._update_ball(dt)
        self.bonuses.update(dt, self.ball, self.players, self.acorn)

    def run(self):
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.03)
            for event in pygame.event.get():
                self.handle_event(event)
            self.update(dt)
            self.renderer.draw(self, self.window)
            pygame.display.flip()
        pygame.quit()
