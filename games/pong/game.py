# games/pong/game.py
#
# PONG! Two paddles, one ball. First to 7 points wins.
#
# How to change things:
#   - Make the ball faster:    change BALL_SPEED in config.py
#   - Make paddles bigger:     change PADDLE_HEIGHT in config.py
#   - Change winning score:    change WINNING_SCORE in config.py
#   - Add a second ball:       copy the ball logic and add ball_2
#
# The game never thinks about drawing — that's the browser's job.
# This file only thinks about rules and positions.

import random
from engine.game_base import GameBase
from games.pong.config import (
    CANVAS_WIDTH, CANVAS_HEIGHT,
    PADDLE_WIDTH, PADDLE_HEIGHT, PADDLE_SPEED,
    BALL_SIZE, BALL_SPEED, BALL_SPEED_MAX, BALL_SPEED_UP,
    WINNING_SCORE,
)


class PongGame(GameBase):

    NAME = "pong"
    TICK_RATE = 30
    ALLOWED_ACTIONS = ["up", "down", "stay"]
    NUM_PLAYERS = 2

    def reset(self) -> dict:
        """Put everything back to starting positions."""
        self.score = {"player_1": 0, "player_2": 0}

        # Player 1 paddle — left side
        self.paddle_1 = {
            "x": 20,
            "y": CANVAS_HEIGHT // 2 - PADDLE_HEIGHT // 2,
        }

        # Player 2 paddle — right side
        self.paddle_2 = {
            "x": CANVAS_WIDTH - 20 - PADDLE_WIDTH,
            "y": CANVAS_HEIGHT // 2 - PADDLE_HEIGHT // 2,
        }

        self._spawn_ball()
        self._game_over = False
        self._winner = None

        return self.get_state()

    def _spawn_ball(self):
        """Place the ball in the centre and give it a random direction."""
        angle = random.choice([-1, 1])
        self.ball = {
            "x":  CANVAS_WIDTH  // 2,
            "y":  CANVAS_HEIGHT // 2,
            "vx": BALL_SPEED * angle,             # positive = right, negative = left
            "vy": BALL_SPEED * random.choice([-1, 1]) * random.uniform(0.5, 1.0),
        }

    def step(self, actions: dict) -> dict:
        """Advance the game by one tick."""

        # Step 1: Move the paddles based on player actions
        self._move_paddle(self.paddle_1, actions.get("player_1", "stay"))
        self._move_paddle(self.paddle_2, actions.get("player_2", "stay"))

        # Step 2: Move the ball
        self.ball["x"] += self.ball["vx"]
        self.ball["y"] += self.ball["vy"]

        # Step 3: Bounce off top and bottom walls
        if self.ball["y"] <= 0:
            self.ball["y"] = 0
            self.ball["vy"] = abs(self.ball["vy"])    # bounce downward

        if self.ball["y"] + BALL_SIZE >= CANVAS_HEIGHT:
            self.ball["y"] = CANVAS_HEIGHT - BALL_SIZE
            self.ball["vy"] = -abs(self.ball["vy"])   # bounce upward

        # Step 4: Check paddle collisions
        if self._ball_hits_paddle(self.ball, self.paddle_1):
            # Hit left paddle — send the ball to the right
            self.ball["x"] = self.paddle_1["x"] + PADDLE_WIDTH + 1
            self.ball["vx"] = abs(self.ball["vx"]) + BALL_SPEED_UP
            self.ball["vx"] = min(self.ball["vx"], BALL_SPEED_MAX)

        if self._ball_hits_paddle(self.ball, self.paddle_2):
            # Hit right paddle — send the ball to the left
            self.ball["x"] = self.paddle_2["x"] - BALL_SIZE - 1
            self.ball["vx"] = -(abs(self.ball["vx"]) + BALL_SPEED_UP)
            self.ball["vx"] = max(self.ball["vx"], -BALL_SPEED_MAX)

        # Step 5: Check if someone scored
        scored = None
        if self.ball["x"] < 0:
            self.score["player_2"] += 1
            scored = "player_2"
            self._spawn_ball()

        elif self.ball["x"] + BALL_SIZE > CANVAS_WIDTH:
            self.score["player_1"] += 1
            scored = "player_1"
            self._spawn_ball()

        # Step 6: Check if the game is over
        for player_id, pts in self.score.items():
            if pts >= WINNING_SCORE:
                self._game_over = True
                self._winner = player_id

        return self.get_state()

    def get_state(self) -> dict:
        """Package everything the browser needs to draw the game."""
        return {
            "canvas_width":  CANVAS_WIDTH,
            "canvas_height": CANVAS_HEIGHT,
            "paddle_width":  PADDLE_WIDTH,
            "paddle_height": PADDLE_HEIGHT,
            "ball_size":     BALL_SIZE,
            "ball":     dict(self.ball),
            "paddle_1": dict(self.paddle_1),
            "paddle_2": dict(self.paddle_2),
            "score":    dict(self.score),
            "game_over": self._game_over,
            "winner":   self._winner,
        }

    def is_game_over(self) -> bool:
        return self._game_over

    def get_winner(self) -> str | None:
        return self._winner

    def get_reward(self, player_id: str, prev_state: dict, new_state: dict) -> float:
        """
        Reward signal for RL agents.
          +1.0 if this player just scored
          -1.0 if this player just conceded
          +0.01 for surviving one more tick (encourages staying in the game)
        """
        prev_score = prev_state["score"].get(player_id, 0)
        new_score  = new_state["score"].get(player_id, 0)

        if new_score > prev_score:
            return 1.0   # scored!

        # Check if the opponent scored
        for pid, pts in new_state["score"].items():
            if pid != player_id:
                if pts > prev_state["score"].get(pid, 0):
                    return -1.0   # conceded

        return 0.01  # survived another tick

    # -----------------------------------------------------------------
    # Private helpers
    # -----------------------------------------------------------------

    def _move_paddle(self, paddle: dict, action: str):
        """Move a paddle up or down, keeping it inside the canvas."""
        if action == "up":
            paddle["y"] -= PADDLE_SPEED
        elif action == "down":
            paddle["y"] += PADDLE_SPEED

        # Clamp to canvas boundaries
        paddle["y"] = max(0, min(CANVAS_HEIGHT - PADDLE_HEIGHT, paddle["y"]))

    def _ball_hits_paddle(self, ball: dict, paddle: dict) -> bool:
        """Returns True if the ball rectangle overlaps the paddle rectangle."""
        ball_left   = ball["x"]
        ball_right  = ball["x"] + BALL_SIZE
        ball_top    = ball["y"]
        ball_bottom = ball["y"] + BALL_SIZE

        paddle_left   = paddle["x"]
        paddle_right  = paddle["x"] + PADDLE_WIDTH
        paddle_top    = paddle["y"]
        paddle_bottom = paddle["y"] + PADDLE_HEIGHT

        return (
            ball_right  > paddle_left  and
            ball_left   < paddle_right and
            ball_bottom > paddle_top   and
            ball_top    < paddle_bottom
        )
