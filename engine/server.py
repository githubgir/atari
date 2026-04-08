# platform/server.py
#
# The web server. It does three things:
#   1. Serves the frontend HTML/JS/CSS files
#   2. Handles WebSocket connections from browsers
#   3. Starts a game loop for each session
#
# You shouldn't need to change this file to add new games.
# Just add a new folder in games/ and it will work automatically.

import asyncio
import json
import uuid
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from engine.game_registry import discover_games, get_game_class, list_games
from engine.game_loop import run_game_loop
from engine.player_interface import HumanPlayer
from engine.session import create_session, get_session, remove_session

# Discover all games on startup
discover_games()

app = FastAPI(title="Atari Arcade Platform")

# Serve frontend files
FRONTEND_DIR = Path(__file__).parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/")
async def serve_frontend():
    """Serve the main frontend page."""
    return FileResponse(str(FRONTEND_DIR / "index.html"))


@app.get("/games")
async def list_available_games():
    """List all available games."""
    return JSONResponse({"games": list_games()})


@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for a game session.

    The browser connects here, sends actions, and receives state updates.
    """
    await websocket.accept()

    session = get_session(session_id)
    if session is None:
        await websocket.send_text(json.dumps({
            "type": "error",
            "message": f"Session '{session_id}' not found. Start a game first.",
        }))
        await websocket.close()
        return

    session.add_websocket(websocket)

    # Send the current game state immediately on connect
    await websocket.send_text(json.dumps({
        "type": "game_init",
        "game": session.game.NAME,
        "tick_rate": session.game.TICK_RATE,
        "allowed_actions": session.game.ALLOWED_ACTIONS,
        "state": session.game.get_state(),
        "status": session.status,
    }))

    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)

            if message["type"] == "action":
                # A human player pressed or released a key
                player_id = message.get("player")
                action = message.get("action", "stay")
                player = session.players.get(player_id)
                if player and isinstance(player, HumanPlayer):
                    player.set_action(action)

    except WebSocketDisconnect:
        session.remove_websocket(websocket)


def create_session_for_game(
    game_name: str,
    player_config: dict[str, str],   # {"player_1": "human", "player_2": "scripted_ai"}
    ai_model_paths: dict[str, str] | None = None,
) -> str:
    """
    Create a new game session and return its session_id.

    player_config maps player_id to player type:
      "human"       — keyboard-controlled human
      "scripted_ai" — rule-based AI
      "rl_ai"       — trained RL agent (needs model path)
    """
    session_id = str(uuid.uuid4())[:8]
    game_class = get_game_class(game_name)
    game = game_class()

    players = {}
    for player_id, player_type in player_config.items():
        if player_type == "human":
            players[player_id] = HumanPlayer(player_id)
        elif player_type == "scripted_ai":
            players[player_id] = _load_scripted_ai(game_name, player_id)
        elif player_type == "rl_ai":
            model_path = (ai_model_paths or {}).get(player_id)
            players[player_id] = _load_rl_agent(game_name, player_id, model_path)
        else:
            raise ValueError(f"Unknown player type: {player_type}")

    session = create_session(session_id, game, players)
    return session_id


def _load_scripted_ai(game_name: str, player_id: str):
    """Dynamically load the scripted AI for a game."""
    import importlib
    module = importlib.import_module(f"games.{game_name}.ai.scripted")
    # Find the first class that has get_action
    for attr_name in dir(module):
        attr = getattr(module, attr_name)
        if isinstance(attr, type) and hasattr(attr, "get_action") and attr.__name__ != "Player":
            return attr(player_id)
    raise ImportError(f"No scripted AI found in games/{game_name}/ai/scripted.py")


def _load_rl_agent(game_name: str, player_id: str, model_path: str | None):
    """Dynamically load the RL agent for a game."""
    import importlib
    module = importlib.import_module(f"games.{game_name}.ai.rl_agent")
    for attr_name in dir(module):
        attr = getattr(module, attr_name)
        if isinstance(attr, type) and hasattr(attr, "get_action") and attr.__name__ != "Player":
            return attr(player_id, model_path=model_path, training=False)
    raise ImportError(f"No RL agent found in games/{game_name}/ai/rl_agent.py")


@app.get("/session/new")
async def new_session(
    game: str = "pong",
    p1: str = "human",
    p2: str = "scripted_ai",
    model: str | None = None,
):
    """
    Create a new game session and start the game loop.

    Query params:
      game  — game name (e.g. "pong")
      p1    — player 1 type: "human" | "scripted_ai" | "rl_ai"
      p2    — player 2 type: "human" | "scripted_ai" | "rl_ai"
      model — path to RL model file (used when p1 or p2 is "rl_ai")
    """
    ai_models = {}
    if p1 == "rl_ai" and model:
        ai_models["player_1"] = model
    if p2 == "rl_ai" and model:
        ai_models["player_2"] = model

    session_id = create_session_for_game(
        game_name=game,
        player_config={"player_1": p1, "player_2": p2},
        ai_model_paths=ai_models or None,
    )

    # Start the game loop as a background task
    session = get_session(session_id)
    if session:
        asyncio.create_task(run_game_loop(session))

    return JSONResponse({
        "session_id": session_id,
        "game": game,
        "player_types": {"player_1": p1, "player_2": p2},
    })


async def start_game_loop(session_id: str):
    """Start the game loop for a session as a background task."""
    session = get_session(session_id)
    if session:
        asyncio.create_task(run_game_loop(session))
