# games/pong/ai/scripted.py
#
# The "dumb but reliable" Pong AI.
# It just chases the ball — no learning involved.
#
# Read this BEFORE looking at rl_agent.py!
# This is as simple as an AI can get.
#
# Can you make it better?
#   - Add a little randomness so it's not perfect
#   - Make it predict where the ball will land
#   - Give it a reaction delay so it feels more human

from engine.player_interface import Player
from games.pong.config import PADDLE_HEIGHT, CANVAS_WIDTH


class PongScriptedAI(Player):
    """
    Simple rule-based Pong AI.

    Strategy: move the paddle toward the ball.
    That's it! Sometimes simple is enough.
    """

    player_type = "scripted_ai"

    def get_action(self, game_state: dict) -> str:
        ball   = game_state["ball"]
        score  = game_state["score"]

        # Figure out which paddle this AI controls
        # Player 1 is on the left, Player 2 is on the right
        if self.player_id == "player_1":
            paddle = game_state["paddle_1"]
        else:
            paddle = game_state["paddle_2"]

        # The centre of our paddle
        paddle_center = paddle["y"] + PADDLE_HEIGHT / 2

        # Dead zone: don't move if we're close enough to the ball
        # (prevents jittering back and forth)
        dead_zone = 6

        if ball["y"] < paddle_center - dead_zone:
            return "up"
        elif ball["y"] > paddle_center + dead_zone:
            return "down"
        else:
            return "stay"
