# tests/test_pong.py
#
# Tests for Pong game logic.
# Run with:  pytest
#
# No browser or server needed — we test game.step() directly.

import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from games.pong.game import PongGame
from games.pong.config import CANVAS_WIDTH, CANVAS_HEIGHT, WINNING_SCORE


def make_game():
    g = PongGame()
    g.reset()
    return g


def test_reset_returns_valid_state():
    g = make_game()
    state = g.get_state()
    assert "ball"     in state
    assert "paddle_1" in state
    assert "paddle_2" in state
    assert "score"    in state
    assert state["score"]["player_1"] == 0
    assert state["score"]["player_2"] == 0
    assert not state["game_over"]


def test_paddles_move_up_and_down():
    g = make_game()
    start_y = g.paddle_1["y"]
    g.step({"player_1": "up", "player_2": "stay"})
    assert g.paddle_1["y"] < start_y

    g.step({"player_1": "down", "player_2": "stay"})
    # Should be back near start (moved up then down)
    assert g.paddle_1["y"] <= start_y + 1


def test_paddle_stays_within_canvas():
    g = make_game()
    # Move paddle up far beyond the top
    for _ in range(200):
        g.step({"player_1": "up", "player_2": "stay"})
    assert g.paddle_1["y"] >= 0

    # Move paddle down far beyond the bottom
    for _ in range(400):
        g.step({"player_1": "down", "player_2": "stay"})
    from games.pong.config import PADDLE_HEIGHT
    assert g.paddle_1["y"] <= CANVAS_HEIGHT - PADDLE_HEIGHT


def test_ball_moves_each_tick():
    g = make_game()
    x0 = g.ball["x"]
    y0 = g.ball["y"]
    g.step({"player_1": "stay", "player_2": "stay"})
    # Ball should have moved
    assert g.ball["x"] != x0 or g.ball["y"] != y0


def test_scoring():
    g = make_game()
    # Force the ball off the left edge to give player_2 a point
    g.ball["x"] = -100
    g.ball["vx"] = -5
    g.step({"player_1": "stay", "player_2": "stay"})
    assert g.score["player_2"] == 1
    assert g.score["player_1"] == 0


def test_game_over_at_winning_score():
    g = make_game()
    g.score["player_1"] = WINNING_SCORE - 1
    # Force a score for player 1
    g.ball["x"] = CANVAS_WIDTH + 100
    g.ball["vx"] = 10
    g.step({"player_1": "stay", "player_2": "stay"})
    assert g.is_game_over()
    assert g.get_winner() == "player_1"


def test_reward_for_scoring():
    g = make_game()
    prev = g.get_state()
    g.score["player_1"] = 1   # Simulate a score
    new = g.get_state()
    reward = g.get_reward("player_1", prev, new)
    assert reward == 1.0


def test_reward_for_conceding():
    g = make_game()
    prev = g.get_state()
    g.score["player_2"] = 1   # Opponent scored
    new = g.get_state()
    reward = g.get_reward("player_1", prev, new)
    assert reward == -1.0


def test_scripted_ai_returns_valid_action():
    from games.pong.ai.scripted import PongScriptedAI
    g = make_game()
    ai = PongScriptedAI("player_2")
    action = ai.get_action(g.get_state())
    assert action in PongGame.ALLOWED_ACTIONS


def test_rl_agent_returns_valid_action():
    from games.pong.ai.rl_agent import PongRLAgent
    g = make_game()
    agent = PongRLAgent("player_2", training=False)
    action = agent.get_action(g.get_state())
    assert action in PongGame.ALLOWED_ACTIONS


def test_rl_agent_learns_without_error():
    from games.pong.ai.rl_agent import PongRLAgent
    g = make_game()
    agent = PongRLAgent("player_2", training=True)
    state = g.reset()
    action = agent.get_action(state)
    new_state = g.step({"player_1": "stay", "player_2": action})
    reward = g.get_reward("player_2", state, new_state)
    # Should not raise
    agent.learn(new_state, reward)
    assert len(agent.q_table) > 0
