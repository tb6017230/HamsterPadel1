"""Power-up object and manager."""
import random
import pygame
from settings import TOP, BOTTOM

PICKUP_RADIUS = 38


class Bonus:
    def __init__(self, kind, position, lifetime=7.0):
        self.kind = kind
        self.position = pygame.Vector2(position)
        self.time_left = lifetime

    def draw(self, surface, acorn_image):
        center = (int(self.position.x), int(self.position.y))
        pygame.draw.circle(surface, (246, 240, 215), center, PICKUP_RADIUS)
        pygame.draw.circle(surface, (225, 180, 40), center, PICKUP_RADIUS, 5)
        if self.kind == "life":
            surface.blit(acorn_image, acorn_image.get_rect(center=center))
        elif self.kind == "slow":
            x, y = center
            pygame.draw.polygon(surface, (130, 90, 200),
                                [(x-18, y-22), (x+18, y-22), (x, y)])
            pygame.draw.polygon(surface, (130, 90, 200),
                                [(x-18, y+22), (x+18, y+22), (x, y)])
        else:
            x, y = center
            pygame.draw.polygon(surface, (60, 150, 220),
                                [(x-20, y-20), (x+20, y-20),
                                 (x+17, y+6), (x, y+24), (x-17, y+6)])


class BonusManager:
    def __init__(self):
        self.current = None
        self.spawn_in = 5.0
        self.slow_left = 0.0
        self.message = ""
        self.message_until = 0

    def reset(self):
        self.current = None
        self.spawn_in = 5.0
        self.slow_left = 0.0
        self.message = ""
        self.message_until = 0

    def update(self, dt, ball, players, acorn_image):
        self.slow_left = max(0.0, self.slow_left - dt)
        if self.current is None:
            self.spawn_in -= dt
            if self.spawn_in <= 0:
                # Preserve the original extra-life spawn rule as requested.
                kinds = ["shield", "slow"] + (["life"] if min(p.lives for p in players) < 3 else [])
                position = pygame.Vector2(random.randint(520, 1016),
                                          random.randint(TOP + 60, BOTTOM - 60))
                self.current = Bonus(random.choice(kinds), position)
            return

        self.current.time_left -= dt
        if (ball.last_hit is not None and
                ball.position.distance_to(self.current.position) <
                PICKUP_RADIUS + ball.radius):
            player = players[ball.last_hit]
            if self.current.kind == "life":
                # Intentionally unchanged: user asked to leave issue #3 alone.
                player.lives = min(3, player.lives + 1)
                text = "EXTRA LIFE"
            elif self.current.kind == "slow":
                self.slow_left = 6.0
                text = "SLOW BALL"
            else:
                player.shield = True
                text = "SHIELD"
            self.message = f"PLAYER {player.index + 1}: {text}"
            self.message_until = pygame.time.get_ticks() + 2200
            self.current = None
            self.spawn_in = random.uniform(6, 9)
        elif self.current.time_left <= 0:
            self.current = None
            self.spawn_in = random.uniform(6, 9)

    def draw(self, surface, acorn_image):
        if self.current:
            self.current.draw(surface, acorn_image)

    @property
    def slow_multiplier(self):
        return 0.55 if self.slow_left > 0 else 1.0
