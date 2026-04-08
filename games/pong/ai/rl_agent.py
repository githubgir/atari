# games/pong/ai/rl_agent.py
#
# The "learning" Pong AI — it gets better the more it plays!
#
# This uses Q-learning, a classic reinforcement learning algorithm.
# Here's the big idea:
#
#   The AI has a "brain" (the Q-table) that stores:
#   "In situation X, action Y has paid off Z points historically."
#
#   At first the brain is empty, so it tries random things.
#   Every time it does something good (scores a point) it
#   remembers "that worked!" and does it more often.
#   Every time it does something bad (concedes a point) it
#   remembers "that was bad!" and does it less.
#
#   Over thousands of games, it learns what to do in most situations.
#
# Notice: get_action() looks EXACTLY the same as in scripted.py.
# The game loop doesn't know the difference between a scripted AI
# and a learning AI. That's the whole point of the Player interface!
#
# PHASE 2 NOTE: Once the Q-table works well for Pong, the next step
# is to swap it for a small neural network (DQN) to handle games
# with larger state spaces like Pac-Man. Look for "PHASE 2" comments.

import pickle
import random
from engine.player_interface import Player
from games.pong.config import (
    CANVAS_WIDTH, CANVAS_HEIGHT, PADDLE_HEIGHT, BALL_SIZE,
)

ACTIONS = ["up", "down", "stay"]

# Q-learning hyperparameters
LEARNING_RATE  = 0.1    # How much to update the Q-table each step (0=never, 1=overwrite)
DISCOUNT       = 0.95   # How much to value future rewards vs immediate ones
EPSILON_START  = 1.0    # Starting exploration rate (100% random at first)
EPSILON_MIN    = 0.05   # Minimum exploration rate (always try random 5% of the time)
EPSILON_DECAY  = 0.9999 # How fast exploration decreases


class PongRLAgent(Player):
    """
    Q-learning agent for Pong.

    During TRAINING: tries random moves often, learns from results, saves model.
    During PLAY:     uses learned Q-table, rarely tries random moves.
    """

    player_type = "rl_ai"

    def __init__(self, player_id: str, model_path: str | None = None, training: bool = False):
        super().__init__(player_id)
        self.training     = training
        self.epsilon      = EPSILON_START if training else EPSILON_MIN
        self.q_table: dict = {}   # The "brain": maps (state_key, action) -> value

        self._last_state_key = None
        self._last_action    = None

        if model_path:
            self._load_model(model_path)

    def get_action(self, game_state: dict) -> str:
        state_key = self._state_to_key(game_state)

        # Epsilon-greedy decision:
        # With probability epsilon: try a random action (explore)
        # Otherwise: pick the action we think is best (exploit)
        if random.random() < self.epsilon:
            action = random.choice(ACTIONS)   # Explore the unknown
        else:
            action = self._best_action(state_key)   # Use what we've learned

        # Remember what we did so learn() can update the Q-table
        self._last_state_key = state_key
        self._last_action    = action
        return action

    def learn(self, new_state: dict, reward: float):
        """
        Update the Q-table based on what just happened.
        Called by the game loop after each tick during training.

        The Q-learning formula:
          new_Q = old_Q + learning_rate * (reward + discount * best_future_Q - old_Q)

        In plain English:
          "Update our belief about this action based on the reward we got
           plus our best guess about how good the situation we're now in."
        """
        if self._last_state_key is None:
            return

        new_state_key = self._state_to_key(new_state)
        old_q         = self._get_q(self._last_state_key, self._last_action)
        best_future_q = max(self._get_q(new_state_key, a) for a in ACTIONS)

        # The core Q-learning update
        updated_q = old_q + LEARNING_RATE * (reward + DISCOUNT * best_future_q - old_q)
        self._set_q(self._last_state_key, self._last_action, updated_q)

        # Slowly reduce exploration as we get better
        if self.training:
            self.epsilon = max(EPSILON_MIN, self.epsilon * EPSILON_DECAY)

    def on_game_over(self, final_state: dict, did_win: bool):
        """Called when a game ends. Give a final win/loss reward."""
        if self._last_state_key and self._last_action and self.training:
            reward = 5.0 if did_win else -5.0
            self.learn(final_state, reward)

    def save_model(self, path: str):
        """Save the Q-table to a file so we can use it later."""
        with open(path, "wb") as f:
            pickle.dump({"q_table": self.q_table, "epsilon": self.epsilon}, f)
        print(f"[RL] Model saved to {path}  ({len(self.q_table)} states learned)")

    # -----------------------------------------------------------------
    # Private helpers
    # -----------------------------------------------------------------

    def _state_to_key(self, state: dict) -> tuple:
        """
        Convert the game state into a small tuple we can use as a dict key.

        We can't store a Q-value for every possible pixel position —
        that would be millions of states. Instead we divide the canvas
        into a grid of "buckets" (each bucket = 40 pixels).

        PHASE 2 NOTE: For Pac-Man's huge state space we'd use a neural
        network instead of buckets. The network takes the raw state as
        input and outputs Q-values directly.
        """
        ball   = state["ball"]
        if self.player_id == "player_1":
            paddle = state["paddle_1"]
        else:
            paddle = state["paddle_2"]

        bucket = 40   # pixels per bucket
        bx = int(ball["x"]  // bucket)
        by = int(ball["y"]  // bucket)
        py = int(paddle["y"] // bucket)

        # Also encode ball direction so the AI knows which way it's heading
        vx_dir = 1 if ball["vx"] > 0 else -1
        vy_dir = 1 if ball["vy"] > 0 else -1

        return (bx, by, py, vx_dir, vy_dir)

    def _get_q(self, state_key: tuple, action: str) -> float:
        """Return the Q-value for a (state, action) pair. Default is 0.0."""
        return self.q_table.get((state_key, action), 0.0)

    def _set_q(self, state_key: tuple, action: str, value: float):
        self.q_table[(state_key, action)] = value

    def _best_action(self, state_key: tuple) -> str:
        """Return the action with the highest Q-value for this state."""
        return max(ACTIONS, key=lambda a: self._get_q(state_key, a))

    def _load_model(self, path: str):
        try:
            with open(path, "rb") as f:
                data = pickle.load(f)
            self.q_table = data.get("q_table", {})
            if not self.training:
                self.epsilon = EPSILON_MIN
            print(f"[RL] Loaded model from {path}  ({len(self.q_table)} states)")
        except FileNotFoundError:
            print(f"[RL] No model found at {path}, starting fresh.")
