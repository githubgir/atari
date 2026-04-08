#!/usr/bin/env python3
# run.py
#
# Start the arcade platform.
#
# Usage examples:
#
#   python run.py pong
#       → Human (P1) vs Scripted AI (P2)
#
#   python run.py pong --p1 human --p2 human
#       → Human vs Human (same keyboard: W/S vs ↑/↓)
#
#   python run.py pong --p1 human --p2 rl_ai --model training/models/pong_rl_v1.pkl
#       → Human vs trained RL agent
#
#   python run.py pong --p1 scripted_ai --p2 scripted_ai
#       → Watch two scripted AIs play each other
#
#   python run.py --list
#       → Show all available games
#
# After starting, open your browser at: http://localhost:8000

import argparse
import webbrowser
import uvicorn
from engine.game_registry import discover_games, list_games
from engine.server import app, create_session_for_game, start_game_loop
from engine.session import get_session


def main():
    parser = argparse.ArgumentParser(
        description="Atari Arcade Platform",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run.py pong                                      # human vs scripted AI
  python run.py pong --p1 human --p2 human               # human vs human
  python run.py pong --p1 human --p2 rl_ai               # human vs RL agent
  python run.py --list                                    # list all games
        """
    )
    parser.add_argument("game", nargs="?", default="pong",
                        help="Game to play (default: pong)")
    parser.add_argument("--p1", default="human",
                        choices=["human", "scripted_ai", "rl_ai"],
                        help="Player 1 type (default: human)")
    parser.add_argument("--p2", default="scripted_ai",
                        choices=["human", "scripted_ai", "rl_ai"],
                        help="Player 2 type (default: scripted_ai)")
    parser.add_argument("--model", default=None,
                        help="Path to RL model file (for rl_ai players)")
    parser.add_argument("--host", default="127.0.0.1",
                        help="Host to bind (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000,
                        help="Port to listen on (default: 8000)")
    parser.add_argument("--list", action="store_true",
                        help="List available games and exit")

    args = parser.parse_args()

    discover_games()

    if args.list:
        print("Available games:")
        for name in list_games():
            print(f"  {name}")
        return

    print(f"\n🕹️  Atari Arcade Platform")
    print(f"   Game:     {args.game}")
    print(f"   Player 1: {args.p1}")
    print(f"   Player 2: {args.p2}")
    if args.model:
        print(f"   Model:    {args.model}")
    print(f"\n   Open your browser at: http://{args.host}:{args.port}")
    print(f"   Press Ctrl+C to quit\n")

    # Store startup config so the server can auto-create the first session
    # The frontend will call /session/new itself, so we just need to serve.
    uvicorn.run(
        app,
        host=args.host,
        port=args.port,
        log_level="warning",
    )


if __name__ == "__main__":
    main()
