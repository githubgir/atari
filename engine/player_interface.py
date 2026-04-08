# platform/player_interface.py
#
# Every player — human or AI — must follow this contract.
#
# The game asks:  "what do you want to do?"
# The player returns one action from the game's allowed list.
#
# That's it. The game doesn't care if you're a human or a robot.
# This is the most important file in the whole platform!


class Player:
    """
    Base class for all players (human or AI).

    To make a new type of player, extend this class and
    implement get_action().
    """

    player_type = "base"   # Override in subclasses

    def __init__(self, player_id: str):
        self.player_id = player_id  # "player_1" or "player_2"

    def get_action(self, game_state: dict) -> str:
        """
        Look at the game state and decide what to do.

        Returns one string from the game's ALLOWED_ACTIONS list.
        Example for Pong: "up", "down", or "stay"
        """
        raise NotImplementedError

    def on_game_over(self, final_state: dict, did_win: bool):
        """
        Called once when the game ends.
        RL agents use this to wrap up their training episode.
        Human players can ignore it — the default does nothing.
        """
        pass


class HumanPlayer(Player):
    """
    A human player whose actions come from keyboard input.

    The server puts the latest keyboard action into self.current_action.
    When the game loop calls get_action(), we return it.
    """

    player_type = "human"

    def __init__(self, player_id: str):
        super().__init__(player_id)
        self.current_action = "stay"   # Updated by the WebSocket handler

    def set_action(self, action: str):
        """Called by the server when a key is pressed or released."""
        self.current_action = action

    def get_action(self, game_state: dict) -> str:
        return self.current_action
