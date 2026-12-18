"""Ball state, movement, acceleration and drawing."""
import random
import pygame
from settings import (WIDTH, BALL_RADIUS, INITIAL_BALL_SPEED_X,
                      INITIAL_BALL_SPEED_Y, MAX_SPEED_MULTIPLIER,
                      ACCELERATION_PER_SECOND, YELLOW)


class Ball:
    def __init__(self):
        self.radius = BALL_RADIUS
        self.position = pygame.Vector2(WIDTH / 2, 565)
        self.velocity = pygame.Vector2(360, 210)
        self.rally_elapsed = 0.0
        self.last_hit = None
        self.missed_side = None
        self.wall_bounced = False
        self.reset()

    @property
    def speed_multiplier(self):
        return min(1.0 + self.rally_elapsed * ACCELERATION_PER_SECOND,
                   MAX_SPEED_MULTIPLIER)

    def reset(self, direction=None):
        self.rally_elapsed = 0.0
        self.position.update(WIDTH / 2, 565)
        if direction is None:
            direction = random.choice((-1, 1))
        self.velocity.update(direction * INITIAL_BALL_SPEED_X,
                             random.choice((-220, -150, 150, 220)))
        self.last_hit = None
        self.missed_side = None
        self.wall_bounced = False

    def update(self, dt, slow_multiplier=1.0):
        self.rally_elapsed += dt
        self.position += self.velocity * dt * self.speed_multiplier * slow_multiplier

    def bounce_side_wall(self, top, bottom):
        if self.position.y - self.radius < top:
            self.position.y = top + self.radius
            self.velocity.y = abs(self.velocity.y)
        elif self.position.y + self.radius > bottom:
            self.position.y = bottom - self.radius
            self.velocity.y = -abs(self.velocity.y)

    def bounce_back_wall(self, left, right):
        if self.position.x - self.radius <= left and self.velocity.x < 0:
            self.position.x = left + self.radius
            self.velocity.x = abs(self.velocity.x)
            self.wall_bounced = True
        elif self.position.x + self.radius >= right and self.velocity.x > 0:
            self.position.x = right - self.radius
            self.velocity.x = -abs(self.velocity.x)
            self.wall_bounced = True

    def hit_paddle(self, player):
        self.last_hit = player.index
        self.missed_side = None
        self.wall_bounced = False
        impact = (self.position.y - player.rect.centery) / (player.rect.height / 2)
        direction = 1 if player.index == 0 else -1
        self.velocity.x = min(700, abs(self.velocity.x) * 1.02) * direction
        self.velocity.y = max(-430, min(430, impact * 430))
        if player.index == 0:
            self.position.x = player.rect.right + self.radius
        else:
            self.position.x = player.rect.left - self.radius

    def draw(self, surface):
        x, y = int(self.position.x), int(self.position.y)
        pygame.draw.circle(surface, (75, 75, 25), (x + 3, y + 5), self.radius + 2)
        pygame.draw.circle(surface, YELLOW, (x, y), self.radius)
        pygame.draw.arc(surface, (255, 255, 190),
                        (x - self.radius + 3, y - self.radius + 3,
                         2 * self.radius - 6, 2 * self.radius - 6), 0.4, 2.8, 3)
