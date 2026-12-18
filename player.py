"""Human-controlled player and paddle."""
import pygame
from settings import (TOP, BOTTOM, LEFT_PADDLE_X, RIGHT_PADDLE_X,
                      PADDLE_WIDTH, PADDLE_HEIGHT, MAX_LIVES)


class Player:
    def __init__(self, index, hamster_image, hamster_offset):
        self.index = index
        x = LEFT_PADDLE_X if index == 0 else RIGHT_PADDLE_X
        self.rect = pygame.Rect(x - PADDLE_WIDTH // 2,
                                555 - PADDLE_HEIGHT // 2,
                                PADDLE_WIDTH, PADDLE_HEIGHT)
        self.hamster_image = hamster_image
        self.hamster_offset = hamster_offset
        self.score = 0
        self.lives = MAX_LIVES
        self.shield = False

    def move_to(self, y):
        self.rect.centery = int(max(TOP + self.rect.height / 2,
                                    min(BOTTOM - self.rect.height / 2, y)))

    def move_by(self, amount):
        self.move_to(self.rect.centery + amount)

    def reset(self):
        self.score = 0
        self.lives = MAX_LIVES
        self.shield = False
        self.move_to(555)

    def draw(self, surface):
        center = self.rect.center
        pos = (center[0] - self.hamster_offset[0],
               center[1] - self.hamster_offset[1])
        surface.blit(self.hamster_image, pos)
        if self.shield:
            pygame.draw.ellipse(surface, (90, 200, 255),
                                self.hamster_image.get_rect(topleft=pos).inflate(16, 16), 6)
