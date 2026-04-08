# platform/game_loop.py
#
# The game loop is the heartbeat of the platform.
#
# Every TICK_RATE times per second it:
#   1. Collects actions from all players
#   2. Calls game.step(actions) to advance the game
#   3. Broadcasts the new state to all connected browsers
#   4. Checks if the game is over
#
# Key idea: the loop drives timing, not the browser.
# The browser just renders whatever state it receives.
# This makes game logic deterministic and easy to test.

import asyncio
from engine.session import Session


async def run_game_loop(session: Session):
    """
    Runs the game loop for one session until the game is over.
    This is an async task — it runs alongside the web server.
    """
    game = session.game
    tick_interval = 1.0 / game.TICK_RATE   # e.g. 1/30 = ~33ms per tick

    # Start the game
    state = game.reset()
    session.status = "running"

    # Tell all browsers the game has started
    await session.broadcast({
        "type": "game_init",
        "game": game.NAME,
        "tick_rate": game.TICK_RATE,
        "allowed_actions": game.ALLOWED_ACTIONS,
        "state": state,
    })

    while not game.is_game_over():
        tick_start = asyncio.get_event_loop().time()

        # Step 1: Ask every player what they want to do
        actions = session.collect_actions()

        # Step 2: Advance the game by one tick
        prev_state = game.get_state()
        new_state = game.step(actions)
        session.tick_count += 1

        # Step 3: Let RL agents learn from what just happened
        for player_id, player in session.players.items():
            if hasattr(player, "learn"):
                reward = game.get_reward(player_id, prev_state, new_state)
                player.learn(new_state, reward)

        # Step 4: Send new state to all browser tabs
        await session.broadcast({
            "type": "state_update",
            "tick": session.tick_count,
            "actions": actions,
            "state": new_state,
        })

        # Step 5: Wait until it's time for the next tick
        elapsed = asyncio.get_event_loop().time() - tick_start
        sleep_time = tick_interval - elapsed
        if sleep_time > 0:
            await asyncio.sleep(sleep_time)

    # Game over — tell everyone who won
    winner = game.get_winner()
    final_state = game.get_state()
    session.status = "finished"

    await session.broadcast({
        "type": "game_over",
        "winner": winner,
        "state": final_state,
        "total_ticks": session.tick_count,
    })

    # Let all players know the game ended
    for player_id, player in session.players.items():
        did_win = (player_id == winner)
        player.on_game_over(final_state, did_win)
