#!/usr/bin/env python3
# training/train.py
#
# Train an RL agent by making it play thousands of games REALLY FAST.
# No browser needed — just the game engine and the AI.
#
# How it works:
#   1. Create the game and two players (RL agent + opponent)
#   2. Play thousands of games at maximum speed (no 30fps cap!)
#   3. After each tick the RL agent learns from what happened
#   4. Over time the agent gets better and better
#   5. Save the trained model to a file
#
# Usage:
#   python training/train.py pong 50000
#   python training/train.py pong 10000 --opponent human_random
#   python training/train.py --help
#
# After training, run:
#   python run.py pong --p1 human --p2 rl_ai --model training/models/pong_rl_v1.pkl

import argparse
import os
import sys
import time

# Make sure the repo root is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from engine.game_registry import discover_games, get_game_class


def train(game_name: str, num_episodes: int, model_path: str, save_every: int = 5000):
    """Run the training loop."""

    discover_games()
    game_class = get_game_class(game_name)

    # Dynamically load the RL agent and scripted opponent
    import importlib
    rl_module      = importlib.import_module(f"games.{game_name}.ai.rl_agent")
    scripted_module = importlib.import_module(f"games.{game_name}.ai.scripted")

    # Find the classes
    RLClass = _find_player_class(rl_module)
    ScriptedClass = _find_player_class(scripted_module)

    # Create the game and players
    game         = game_class()
    rl_agent     = RLClass("player_2", training=True)
    opponent     = ScriptedClass("player_1")

    print(f"\n🤖 Training {game_name} RL agent for {num_episodes:,} episodes")
    print(f"   Opponent: scripted AI")
    print(f"   Model will be saved to: {model_path}\n")

    wins       = 0
    losses     = 0
    start_time = time.time()

    for episode in range(1, num_episodes + 1):
        state = game.reset()

        while not game.is_game_over():
            # Both players decide their action
            action_1 = opponent.get_action(state)
            action_2 = rl_agent.get_action(state)

            prev_state = game.get_state()

            # Advance the game
            new_state = game.step({
                "player_1": action_1,
                "player_2": action_2,
            })

            # Give the RL agent a reward signal and let it learn
            reward = game.get_reward("player_2", prev_state, new_state)
            rl_agent.learn(new_state, reward)

            state = new_state

        # End of episode
        winner = game.get_winner()
        did_win = (winner == "player_2")
        rl_agent.on_game_over(state, did_win)

        if did_win:
            wins += 1
        elif winner is not None:
            losses += 1

        # Print progress every 1000 episodes
        if episode % 1000 == 0:
            win_rate = wins / episode * 100
            elapsed  = time.time() - start_time
            eps_per_sec = episode / elapsed
            print(
                f"  Episode {episode:>6,} / {num_episodes:,} | "
                f"Win rate: {win_rate:5.1f}% | "
                f"ε={rl_agent.epsilon:.3f} | "
                f"{eps_per_sec:.0f} eps/sec | "
                f"States: {len(rl_agent.q_table):,}"
            )

        # Periodically save a checkpoint
        if episode % save_every == 0:
            rl_agent.save_model(model_path)

    # Final save
    rl_agent.save_model(model_path)

    total_time = time.time() - start_time
    print(f"\n✅ Training complete in {total_time:.1f}s")
    print(f"   Final win rate: {wins / num_episodes * 100:.1f}%")
    print(f"   Q-table size:   {len(rl_agent.q_table):,} states")
    print(f"   Model saved to: {model_path}")
    print(f"\nTo play against your trained AI:")
    print(f"  python run.py {game_name} --p1 human --p2 rl_ai --model {model_path}")


def _find_player_class(module):
    """Find the first Player subclass in a module."""
    from engine.player_interface import Player
    for attr_name in dir(module):
        attr = getattr(module, attr_name)
        if (
            isinstance(attr, type)
            and issubclass(attr, Player)
            and attr is not Player
        ):
            return attr
    raise ImportError(f"No Player subclass found in {module.__name__}")


def main():
    parser = argparse.ArgumentParser(
        description="Train an RL agent for an arcade game",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python training/train.py pong 10000          # quick training run
  python training/train.py pong 100000         # full training run
        """
    )
    parser.add_argument("game", help="Game to train (e.g. pong)")
    parser.add_argument("episodes", type=int, nargs="?", default=50000,
                        help="Number of training episodes (default: 50000)")
    parser.add_argument("--output", default=None,
                        help="Path to save the model (default: training/models/<game>_rl_v1.pkl)")
    parser.add_argument("--save-every", type=int, default=5000,
                        help="Save checkpoint every N episodes (default: 5000)")
    args = parser.parse_args()

    if args.output is None:
        os.makedirs("training/models", exist_ok=True)
        args.output = f"training/models/{args.game}_rl_v1.pkl"

    train(args.game, args.episodes, args.output, args.save_every)


if __name__ == "__main__":
    main()
