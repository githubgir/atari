// renderers/pong.js
//
// This file knows how to DRAW Pong onto the canvas.
// It doesn't know anything about game rules.
// It just takes the state dictionary and paints it.
//
// The only function you need to call from outside is:
//   draw(state, canvas)

export function draw(state, canvas) {
  const ctx = canvas.getContext("2d");

  const W = state.canvas_width  || canvas.width;
  const H = state.canvas_height || canvas.height;
  const PW = state.paddle_width  || 12;
  const PH = state.paddle_height || 80;
  const BS = state.ball_size     || 12;

  // Resize canvas if needed (first frame)
  if (canvas.width !== W || canvas.height !== H) {
    canvas.width  = W;
    canvas.height = H;
  }

  // --- Background ---
  ctx.fillStyle = "#000";
  ctx.fillRect(0, 0, W, H);

  // --- Centre dashed line ---
  ctx.setLineDash([10, 10]);
  ctx.strokeStyle = "#333";
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(W / 2, 0);
  ctx.lineTo(W / 2, H);
  ctx.stroke();
  ctx.setLineDash([]);

  // --- Paddles ---
  ctx.fillStyle = "#fff";
  ctx.fillRect(state.paddle_1.x, state.paddle_1.y, PW, PH);
  ctx.fillRect(state.paddle_2.x, state.paddle_2.y, PW, PH);

  // --- Ball ---
  ctx.fillStyle = "#fff";
  ctx.fillRect(state.ball.x, state.ball.y, BS, BS);

  // --- Score ---
  ctx.fillStyle = "#fff";
  ctx.font = "bold 48px 'Courier New', monospace";
  ctx.textAlign = "center";
  ctx.fillText(state.score.player_1 ?? 0, W / 4,     60);
  ctx.fillText(state.score.player_2 ?? 0, W * 3 / 4, 60);
}
