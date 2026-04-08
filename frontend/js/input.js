// input.js
//
// Listens for keyboard events and sends player actions to the server.
//
// Key layout (shared screen, same keyboard):
//   Player 1 (left):   W = up,  S = down
//   Player 2 (right):  ↑ = up,  ↓ = down
//
// How it works:
//   keydown → send the action ("up" or "down")
//   keyup   → send "stay" (stop moving)
//
// This means holding a key keeps moving the paddle.

const KEY_MAP = {
  // Player 1
  "KeyW":       { player: "player_1", action: "up"   },
  "KeyS":       { player: "player_1", action: "down" },
  // Player 2
  "ArrowUp":    { player: "player_2", action: "up"   },
  "ArrowDown":  { player: "player_2", action: "down" },
};

export class InputHandler {
  constructor(sendFn) {
    // sendFn(playerId, action) — usually connection.sendAction
    this.sendFn = sendFn;
    this._boundKeyDown = this._onKeyDown.bind(this);
    this._boundKeyUp   = this._onKeyUp.bind(this);
  }

  attach() {
    window.addEventListener("keydown", this._boundKeyDown);
    window.addEventListener("keyup",   this._boundKeyUp);
  }

  detach() {
    window.removeEventListener("keydown", this._boundKeyDown);
    window.removeEventListener("keyup",   this._boundKeyUp);
  }

  _onKeyDown(e) {
    const mapping = KEY_MAP[e.code];
    if (!mapping) return;
    e.preventDefault();   // stop arrow keys from scrolling the page
    this.sendFn(mapping.player, mapping.action);
  }

  _onKeyUp(e) {
    const mapping = KEY_MAP[e.code];
    if (!mapping) return;
    this.sendFn(mapping.player, "stay");
  }
}
