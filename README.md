# 🕹️ Atari Arcade Platform

A series of classic 2D arcade games that can be played by humans and AI agents,
built to show how arcade games work and how AI learns to play them.

## Games
| Game | Status | AI Support |
|------|--------|-----------|
| Pong | ✅ Ready | Scripted + RL |
| Space Invaders | 🔜 Coming | — |
| Pac-Man | 🔜 Coming | — |

---

## Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Play Pong (you vs AI)
```bash
python run.py pong
```
Open your browser at **http://localhost:8000**

### 3. Play human vs human
```bash
python run.py pong --p1 human --p2 human
```

**Controls:**
- Player 1 (left): `W` up, `S` down
- Player 2 (right): `↑` up, `↓` down

---

## Training the AI

The AI starts knowing nothing and gets better by playing thousands of games:

```bash
# Quick training run (a few minutes)
python training/train.py pong 10000

# Full training run
python training/train.py pong 100000

# Then play against your trained AI
python run.py pong --p1 human --p2 rl_ai --model training/models/pong_rl_v1.pkl
```

Watch the win rate go up as the AI learns!

---

## Project Structure

```
atari/
├── platform/          # The engine — runs all games
│   ├── game_base.py   # What every game must implement
│   ├── player_interface.py  # What every player (human or AI) must implement
│   ├── game_loop.py   # Ticks the game 30 times per second
│   └── server.py      # Web server + WebSocket hub
│
├── games/
│   └── pong/
│       ├── game.py    # All Pong rules — read this first!
│       ├── config.py  # Tweak speed, size, score to taste
│       └── ai/
│           ├── scripted.py   # Simple "chase the ball" AI
│           └── rl_agent.py   # AI that learns by playing
│
├── training/
│   └── train.py       # Run games at full speed to train the AI
│
└── frontend/          # What your browser shows
    ├── index.html
    └── js/
        └── renderers/
            └── pong.js  # Draws Pong onto the canvas
```

## Running Tests
```bash
pytest
```

---

## How to Add a New Game

1. Create a new folder: `games/your_game/`
2. Copy `games/pong/game.py` as a starting point
3. Update `NAME`, `ALLOWED_ACTIONS`, and implement `reset()`, `step()`, `get_state()`
4. Create `games/your_game/ai/scripted.py` with a simple AI
5. Add a renderer at `frontend/js/renderers/your_game.js`
6. Register the renderer in `frontend/js/main.js`

That's it — the platform discovers it automatically!

---

## How the AI Learns (Q-Learning)

1. The AI starts by doing **random** things
2. When it does something good (scores a point) it gets a **reward (+1)**
3. When it does something bad (concedes) it gets a **penalty (-1)**
4. It keeps a **Q-table**: a table of "in situation X, action Y is worth Z points"
5. Over thousands of games, it fills in the table and learns what works
6. The more it trains, the less random it becomes

Open `games/pong/ai/rl_agent.py` to see exactly how this works!
