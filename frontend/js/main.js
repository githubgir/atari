// main.js
//
// The entry point for the frontend.
//
// On page load:
//   1. Ask the server which games are available
//   2. Show the menu so the user can pick a game
//   3. When a game is picked, create a session and connect via WebSocket
//   4. Route incoming state updates to the right renderer
//   5. Handle game-over, restart, and back-to-menu

import { Connection }   from "/static/js/connection.js";
import { InputHandler } from "/static/js/input.js";
import { UI }           from "/static/js/ui.js";
import { draw as drawPong } from "/static/js/renderers/pong.js";

// Map game names to their draw functions
// Add a new entry here when you add a new renderer!
const RENDERERS = {
  "pong": drawPong,
  // "space_invaders": drawSpaceInvaders,
  // "pacman": drawPacman,
};

// ----------------------------------------------------------------
// State
// ----------------------------------------------------------------
const ui         = new UI();
let connection   = null;
let inputHandler = null;
let currentGame  = null;
let playerTypes  = {};   // {"player_1": "human", "player_2": "scripted_ai"}
let renderFn     = null;

// ----------------------------------------------------------------
// Startup: load game list from server
// ----------------------------------------------------------------
async function init() {
  try {
    const resp  = await fetch("/games");
    const data  = await resp.json();
    const games = data.games || [];
    ui.populateGameMenu(games, startGame);
  } catch (e) {
    console.error("[main] Could not load game list:", e);
  }
}

// ----------------------------------------------------------------
// Start a game session
// ----------------------------------------------------------------
async function startGame(gameName) {
  // Ask the server to create a new session
  const resp = await fetch(`/session/new?game=${gameName}&p1=human&p2=scripted_ai`);
  if (!resp.ok) {
    console.error("[main] Could not create session:", await resp.text());
    return;
  }
  const data = await resp.json();
  const sessionId = data.session_id;
  playerTypes     = data.player_types || {};
  currentGame     = gameName;
  renderFn        = RENDERERS[gameName] || null;

  // Switch from menu to game view
  ui.hideMenu();
  ui.setGameName(gameName);
  ui.hideOverlay();

  // Connect WebSocket
  if (connection) connection.close();
  connection = new Connection(sessionId);
  connection.onMessage = handleMessage;
  connection.onClose   = () => console.log("[main] WebSocket closed");
  connection.connect();

  // Start capturing keyboard input
  if (inputHandler) inputHandler.detach();
  inputHandler = new InputHandler((playerId, action) => {
    connection.sendAction(playerId, action);
  });
  inputHandler.attach();
}

// ----------------------------------------------------------------
// Handle messages from the server
// ----------------------------------------------------------------
function handleMessage(msg) {
  switch (msg.type) {
    case "game_init":
    case "state_update":
      if (msg.state) {
        renderState(msg.state);
        if (msg.state.score) ui.setScore(msg.state.score);
      }
      break;

    case "game_over":
      if (msg.state) {
        renderState(msg.state);
        if (msg.state.score) ui.setScore(msg.state.score);
      }
      ui.showGameOver(msg.winner, playerTypes);
      if (inputHandler) inputHandler.detach();
      break;

    case "error":
      console.error("[server]", msg.message);
      break;
  }
}

// ----------------------------------------------------------------
// Render the current game state
// ----------------------------------------------------------------
function renderState(state) {
  if (renderFn) {
    renderFn(state, ui.canvas);
  }
}

// ----------------------------------------------------------------
// UI button callbacks
// ----------------------------------------------------------------
ui.onMenuClick(() => {
  if (connection) connection.close();
  if (inputHandler) inputHandler.detach();
  currentGame = null;
  renderFn    = null;
  ui.showMenu();
});

ui.onRestartClick(() => {
  if (currentGame) {
    ui.hideOverlay();
    startGame(currentGame);
  }
});

// ----------------------------------------------------------------
// Go!
// ----------------------------------------------------------------
init();
