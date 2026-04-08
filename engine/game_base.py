# platform/game_base.py
#
# Every game (Pong, Space Invaders, Pac-Man) extends GameBase.
#
# The platform calls these methods. Each game fills them in.
# If you want to add a new game, copy the pong/ folder and
# override all the methods below!


class GameBase:
    """
    The contract every game must follow.

    The platform doesn't know or care what the game is —
    it just calls reset(), step(), get_state(), and is_game_over().
    """

    # Override these in your game class
    NAME = "unnamed_game"       # e.g. "pong", "space_invaders"
    TICK_RATE = 30              # How many times per second the game updates
    ALLOWED_ACTIONS = []        # e.g. ["up", "down", "stay"]
    NUM_PLAYERS = 2             # How many players the game needs

    def reset(self) -> dict:
        """
        Start a fresh game. Returns the initial game state.
        Called at the start of every new game.
        """
        raise NotImplementedError

    def step(self, actions: dict) -> dict:
        """
        Advance the game by one tick.

        actions is a dictionary like:
            {"player_1": "up", "player_2": "stay"}

        Returns the new game state as a plain dictionary.
        """
        raise NotImplementedError

    def get_state(self) -> dict:
        """Return the current game state as a plain dictionary."""
        raise NotImplementedError

    def is_game_over(self) -> bool:
        """Returns True when the game has finished."""
        raise NotImplementedError

    def get_winner(self) -> str | None:
        """
        Returns the winning player_id (e.g. "player_1"),
        or None if the game is a draw or not yet finished.
        """
        return None

    def get_reward(self, player_id: str, prev_state: dict, new_state: dict) -> float:
        """
        Returns a reward signal for an RL agent after one step.
        Override this per game to shape the AI's learning.

        Examples:
          +1.0 for scoring a point
          -1.0 for losing a point
           0.0 for everything else
        """
        return 0.0
