# platform/session.py
#
# A Session holds one active game plus its players and browser connections.
# Every time someone starts a game, a new Session is created.
#
# Think of it like a game room: it knows who's playing,
# what game is running, and which browser tabs are watching.

import asyncio
from fastapi import WebSocket
from engine.game_base import GameBase
from engine.player_interface import Player


class Session:
    def __init__(
        self,
        session_id: str,
        game: GameBase,
        players: dict[str, Player],
    ):
        self.session_id = session_id
        self.game = game
        self.players = players          # {"player_1": Player, "player_2": Player}
        self.websockets: list[WebSocket] = []
        self.status = "waiting"         # "waiting" | "running" | "finished"
        self.tick_count = 0

    def add_websocket(self, ws: WebSocket):
        self.websockets.append(ws)

    def remove_websocket(self, ws: WebSocket):
        if ws in self.websockets:
            self.websockets.remove(ws)

    async def broadcast(self, message: dict):
        """Send a message to every browser tab watching this session."""
        import json
        dead = []
        for ws in self.websockets:
            try:
                await ws.send_text(json.dumps(message))
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.remove_websocket(ws)

    def collect_actions(self) -> dict[str, str]:
        """Ask every player for their current action."""
        actions = {}
        state = self.game.get_state()
        for player_id, player in self.players.items():
            actions[player_id] = player.get_action(state)
        return actions


# Global session store: session_id -> Session
_sessions: dict[str, Session] = {}


def create_session(session_id: str, game: GameBase, players: dict[str, Player]) -> Session:
    session = Session(session_id, game, players)
    _sessions[session_id] = session
    return session


def get_session(session_id: str) -> Session | None:
    return _sessions.get(session_id)


def remove_session(session_id: str):
    _sessions.pop(session_id, None)


def list_sessions() -> list[str]:
    return list(_sessions.keys())
