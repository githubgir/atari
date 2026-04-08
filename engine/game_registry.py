# platform/game_registry.py
#
# Automatically finds all games in the games/ folder.
# When you add a new game folder with a game.py, it appears here
# automatically — no need to register it anywhere!

import importlib
import os
from engine.game_base import GameBase

# Maps game name (e.g. "pong") to its GameBase subclass
_registry: dict[str, type[GameBase]] = {}


def discover_games(games_dir: str = None):
    """
    Scan the games/ directory and load all game classes.
    Called once at server startup.
    """
    if games_dir is None:
        # Default: games/ folder next to this file's parent
        games_dir = os.path.join(os.path.dirname(__file__), "..", "games")

    games_dir = os.path.abspath(games_dir)

    for entry in sorted(os.listdir(games_dir)):
        game_path = os.path.join(games_dir, entry)
        game_module_path = os.path.join(game_path, "game.py")

        if not os.path.isdir(game_path):
            continue
        if not os.path.exists(game_module_path):
            continue

        # Dynamically import games/<entry>/game.py
        module_name = f"games.{entry}.game"
        try:
            module = importlib.import_module(module_name)
        except Exception as e:
            print(f"[registry] Could not load {module_name}: {e}")
            continue

        # Find the GameBase subclass inside the module
        for attr_name in dir(module):
            attr = getattr(module, attr_name)
            if (
                isinstance(attr, type)
                and issubclass(attr, GameBase)
                and attr is not GameBase
            ):
                game_instance = attr()
                name = game_instance.NAME
                _registry[name] = attr
                print(f"[registry] Loaded game: {name}")
                break


def get_game_class(name: str) -> type[GameBase]:
    """Returns the game class for a given name, e.g. get_game_class("pong")."""
    if not _registry:
        discover_games()
    if name not in _registry:
        raise ValueError(f"Unknown game '{name}'. Available: {list(_registry.keys())}")
    return _registry[name]


def list_games() -> list[str]:
    """Returns a list of all available game names."""
    if not _registry:
        discover_games()
    return list(_registry.keys())
