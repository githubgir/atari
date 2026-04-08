// ui.js
//
// Manages the HTML around the canvas — the menu, HUD, and game-over overlay.
// Nothing about game logic lives here; it's purely about showing/hiding UI.

export class UI {
  constructor() {
    this.menu          = document.getElementById("menu");
    this.gameContainer = document.getElementById("game-container");
    this.gameButtons   = document.getElementById("game-buttons");
    this.loadingGames  = document.getElementById("loading-games");
    this.hudGameName   = document.getElementById("hud-game-name");
    this.hudScore      = document.getElementById("hud-score");
    this.overlay       = document.getElementById("overlay");
    this.overlayTitle  = document.getElementById("overlay-title");
    this.overlaySub    = document.getElementById("overlay-subtitle");
    this.btnMenu       = document.getElementById("btn-menu");
    this.btnMenu2      = document.getElementById("btn-menu-2");
    this.btnRestart    = document.getElementById("btn-restart");
    this.controls      = document.getElementById("controls-legend");
    this.canvas        = document.getElementById("game-canvas");
  }

  // ---------- Menu ----------

  showMenu() {
    this.menu.classList.remove("hidden");
    this.gameContainer.classList.add("hidden");
    this.controls.classList.add("hidden");
  }

  hideMenu() {
    this.menu.classList.add("hidden");
    this.gameContainer.classList.remove("hidden");
    this.controls.classList.remove("hidden");
  }

  populateGameMenu(gameNames, onSelect) {
    this.loadingGames.remove();
    gameNames.forEach(name => {
      const btn = document.createElement("button");
      btn.className = "game-btn";
      btn.textContent = name.replace("_", " ");
      btn.addEventListener("click", () => onSelect(name));
      this.gameButtons.appendChild(btn);
    });
  }

  // ---------- HUD ----------

  setGameName(name) {
    this.hudGameName.textContent = name.toUpperCase().replace("_", " ");
  }

  setScore(score) {
    // score is an object like {player_1: 3, player_2: 5}
    const p1 = score["player_1"] ?? 0;
    const p2 = score["player_2"] ?? 0;
    this.hudScore.textContent = `${p1}  –  ${p2}`;
  }

  // ---------- Game-over overlay ----------

  showGameOver(winner, playerTypes) {
    this.overlay.classList.remove("hidden");

    if (winner === null) {
      this.overlayTitle.textContent = "DRAW";
      this.overlaySub.textContent   = "";
    } else {
      const playerNum = winner === "player_1" ? "1" : "2";
      const ptype = (playerTypes || {})[winner] || "";
      const label = ptype === "human" ? `PLAYER ${playerNum}` : `AI`;
      this.overlayTitle.textContent = `${label} WINS`;
      this.overlaySub.textContent   = winner.replace("_", " ").toUpperCase();
    }
  }

  hideOverlay() {
    this.overlay.classList.add("hidden");
  }

  // ---------- Button callbacks ----------

  onMenuClick(fn) {
    this.btnMenu.addEventListener("click", fn);
    this.btnMenu2.addEventListener("click", fn);
  }

  onRestartClick(fn) {
    this.btnRestart.addEventListener("click", fn);
  }
}
