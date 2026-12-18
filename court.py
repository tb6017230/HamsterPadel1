"""Court geometry and wall behaviour."""
from settings import TOP, BOTTOM, BALL_RADIUS, BACK_WALL_LEFT, BACK_WALL_RIGHT


class Court:
    """The simplified 2D padel court: side glass and two back walls."""
    def __init__(self):
        self.top = TOP
        self.bottom = BOTTOM
        self.left_back_wall = BACK_WALL_LEFT
        self.right_back_wall = BACK_WALL_RIGHT

    def reflect_y(self, y):
        """Predict a vertical coordinate after any number of side-wall bounces."""
        low, high = self.top + BALL_RADIUS, self.bottom - BALL_RADIUS
        span = high - low
        value = (y - low) % (2 * span)
        if value > span:
            value = 2 * span - value
        return low + value
