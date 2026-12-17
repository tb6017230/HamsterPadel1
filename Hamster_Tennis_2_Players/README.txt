HAMSTER PADEL — object-oriented Pygame version

INSTALL
  python -m pip install -r requirements.txt

RUN
  python main.py

GAME MODES
- Play with Bot: Player 1 uses W/S; the computer controls the right hamster.
- Play with Friend: Player 1 uses W/S; Player 2 uses Up/Down arrows.
- Mouse/touch: drag on your half of the court to move your hamster.
  In Bot mode, the right half cannot be used to control the computer.

CONTROLS
- Space or Esc: pause/resume.
- R: restart after game over.
- Main menu: choose Bot, Friend, or Exit.
- Game over: replay, return to menu, or exit.

GAMEPLAY
- Each side starts with 3 lives.
- Missing the ball gives the opponent a point.
- A shield protects one life, but the opponent still receives the point.
- Bonuses: shield, temporary slow ball, and extra life.
- The extra-life bonus behaviour is kept from the previous version.
- The ball gradually accelerates during a rally, up to 1.8x speed.
- The ball rebounds from the top/bottom side glass and the left/right back walls.
  After a back-wall rebound, the player can still return the ball. If the ball
  passes that player again without being hit, the opponent scores.

PROJECT STRUCTURE
- main.py: program entry point.
- game.py: Game class; event handling, game states, scoring and update loop.
- ball.py: Ball class; movement, acceleration, wall and paddle collisions.
- player.py: Player class; paddle, lives, score, shield and movement.
- bot.py: Bot class; predicts the ball's vertical landing point.
- bonus.py: Bonus and BonusManager classes; power-up logic and drawing.
- court.py: Court class; court boundaries and trajectory reflection.
- renderer.py: Renderer class; all drawing and cached display surfaces.
- settings.py: shared constants and UI rectangles.

The project uses Python 3 and Pygame.
