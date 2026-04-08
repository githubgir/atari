# games/pong/config.py
#
# All the numbers that control how Pong feels.
# Change these to make the game faster, slower, bigger, or longer!
#
# Try it:
#   BALL_SPEED = 12   (faster ball!)
#   WINNING_SCORE = 3 (shorter game!)
#   PADDLE_HEIGHT = 120 (giant paddle — easy mode)

# --- Canvas size (pixels) ---
CANVAS_WIDTH  = 800
CANVAS_HEIGHT = 500

# --- Paddle ---
PADDLE_WIDTH  = 12
PADDLE_HEIGHT = 80
PADDLE_SPEED  = 7    # pixels per tick

# --- Ball ---
BALL_SIZE  = 12
BALL_SPEED = 6       # pixels per tick (starting speed)
BALL_SPEED_MAX = 14  # ball speeds up on paddle hits, capped here
BALL_SPEED_UP  = 0.4 # how much faster each paddle hit makes the ball

# --- Scoring ---
WINNING_SCORE = 7    # first to this score wins
