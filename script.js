const DEFAULT_SECONDS = 120; // 2 minutos por round
let secondsLeft = DEFAULT_SECONDS;
let intervalId = null;
let round = 1;

const state = {
  red: { score: 0, fouls: 0 },
  blue: { score: 0, fouls: 0 }
};

function render() {
  document.getElementById("score-red").textContent = state.red.score;
  document.getElementById("score-blue").textContent = state.blue.score;
  document.getElementById("fouls-red").textContent = state.red.fouls;
  document.getElementById("fouls-blue").textContent = state.blue.fouls;
  document.getElementById("round").textContent = round;

  const mins = String(Math.floor(secondsLeft / 60)).padStart(2, "0");
  const secs = String(secondsLeft % 60).padStart(2, "0");
  document.getElementById("timer").textContent = `${mins}:${secs}`;
}

function addScore(corner, delta) {
  state[corner].score = Math.max(0, state[corner].score + delta);
  render();
}

function resetScore(corner) {
  state[corner].score = 0;
  render();
}

function resetScores() {
  state.red.score = 0;
  state.blue.score = 0;
  render();
}

function addFoul(corner, delta) {
  state[corner].fouls = Math.max(0, state[corner].fouls + delta);
  render();
}

function changeRound(delta) {
  round = Math.max(1, round + delta);
  resetTimer();
  render();
}

function toggleTimer() {
  const btn = document.getElementById("toggleBtn");
  if (intervalId) {
    clearInterval(intervalId);
    intervalId = null;
    btn.textContent = "Iniciar";
    btn.className = "btn-start";
  } else {
    btn.textContent = "Pausar";
    btn.className = "btn-pause";
    intervalId = setInterval(() => {
      if (secondsLeft > 0) {
        secondsLeft -= 1;
        render();
      } else {
        clearInterval(intervalId);
        intervalId = null;
        btn.textContent = "Iniciar";
        btn.className = "btn-start";
      }
    }, 1000);
  }
}

function resetTimer() {
  if (intervalId) {
    clearInterval(intervalId);
    intervalId = null;
  }
  secondsLeft = DEFAULT_SECONDS;
  const btn = document.getElementById("toggleBtn");
  btn.textContent = "Iniciar";
  btn.className = "btn-start";
  render();
}

function resetMatch() {
  if (!confirm("¿Reiniciar puntaje, faltas y round a 1?")) return;
  state.red = { score: 0, fouls: 0 };
  state.blue = { score: 0, fouls: 0 };
  round = 1;
  resetTimer();
  render();
}

// Inicializa la vista al cargar la página
render();