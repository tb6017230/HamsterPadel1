"""Predictive computer opponent."""
import random


class Bot:
    def __init__(self, player, court, max_speed=430):
        self.player = player
        self.court = court
        self.max_speed = max_speed
        self.reaction_timer = 0.0
        self.aim_error = 0.0

    def update(self, ball, dt):
        self.reaction_timer -= dt
        if self.reaction_timer <= 0:
            self.reaction_timer = 0.35
            # A small changing error keeps the bot beatable.
            self.aim_error = random.uniform(-24, 24)

        target = 555.0
        if ball.velocity.x > 0:
            travel_time = max(0.0, (self.player.rect.centerx - ball.position.x) /
                              max(1.0, ball.velocity.x))
            predicted_y = ball.position.y + ball.velocity.y * travel_time
            target = self.court.reflect_y(predicted_y) + self.aim_error
        delta = target - self.player.rect.centery
        if abs(delta) < 9:
            return
        movement = max(-self.max_speed * dt,
                       min(self.max_speed * dt, delta))
        self.player.move_by(movement)
