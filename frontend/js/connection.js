// connection.js
//
// Manages the WebSocket connection to the game server.
//
// The server pushes state updates (game_init, state_update, game_over).
// We push back keyboard actions (action messages).
//
// Usage:
//   const conn = new Connection(sessionId);
//   conn.onMessage = (msg) => { /* handle it */ };
//   conn.sendAction("player_1", "up");

export class Connection {
  constructor(sessionId) {
    this.sessionId = sessionId;
    this.ws = null;
    this.onMessage = null;   // Set this to handle incoming messages
    this.onClose   = null;   // Called when connection closes
  }

  connect() {
    const protocol = location.protocol === "https:" ? "wss" : "ws";
    const url = `${protocol}://${location.host}/ws/${this.sessionId}`;
    this.ws = new WebSocket(url);

    this.ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      if (this.onMessage) this.onMessage(msg);
    };

    this.ws.onclose = () => {
      if (this.onClose) this.onClose();
    };

    this.ws.onerror = (err) => {
      console.error("[connection] WebSocket error:", err);
    };
  }

  sendAction(playerId, action) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({
        type:   "action",
        player: playerId,
        action: action,
      }));
    }
  }

  close() {
    if (this.ws) this.ws.close();
  }
}
