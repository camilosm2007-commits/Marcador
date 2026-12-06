let roundDurationSeconds = 120; // Duración base configurable (por defecto 2:00)
let secondsLeft = roundDurationSeconds;
let intervalId = null;
let round = 1;
let audioCtx = null;

const state = {
  red: { score: 0, fouls: 0 },
  blue: { score: 0, fouls: 0 }
};

function getAudioContext() {
  if (!audioCtx) {
    const AudioContextClass = window.AudioContext || window.webkitAudioContext;
    if (AudioContextClass) {
      audioCtx = new AudioContextClass();
    }
  }
  if (audioCtx && audioCtx.state === "suspended") {
    audioCtx.resume();
  }
  return audioCtx;
}

// Genera un golpe de campana metálica con armónicos y decaimiento natural
function playSingleBellHit(startOffset = 0) {
  const ctx = getAudioContext();
  if (!ctx) return;

  const now = ctx.currentTime + startOffset;
  const partials = [
    { freq: 880, gain: 0.35, decay: 1.4 },
    { freq: 1318.5, gain: 0.20, decay: 1.0 },
    { freq: 1760, gain: 0.14, decay: 0.75 },
    { freq: 2489, gain: 0.08, decay: 0.45 }
  ];

  partials.forEach((p) => {
    const osc = ctx.createOscillator();
    const gainNode = ctx.createGain();

    osc.type = "sine";
    osc.frequency.setValueAtTime(p.freq, now);

    gainNode.gain.setValueAtTime(0.0001, now);
    gainNode.gain.exponentialRampToValueAtTime(p.gain, now + 0.012);
    gainNode.gain.exponentialRampToValueAtTime(0.0001, now + p.decay);

    osc.connect(gainNode);
    gainNode.connect(ctx.destination);

    osc.start(now);
    osc.stop(now + p.decay + 0.05);
  });
}

// Triple campanada clásica al terminar el round
function ringEndOfRoundBell() {
  playSingleBellHit(0);
  playSingleBellHit(0.45);
  playSingleBellHit(0.9);
}

function testBell() {
  playSingleBellHit(0);
}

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

function applyCustomTime() {
  const minInput = document.getElementById("customMinutes");
  const secInput = document.getElementById("customSeconds");

  let mins = parseInt(minInput.value, 10);
  let secs = parseInt(secInput.value, 10);

  if (isNaN(mins) || mins < 0) mins = 0;
  if (isNaN(secs) || secs < 0) secs = 0;
  if (secs > 59) secs = 59;

  const total = mins * 60 + secs;
  if (total <= 0) {
    alert("Ingresa una duración mayor a 0 segundos.");
    return;
  }

  minInput.value = mins;
  secInput.value = secs;

  if (intervalId) {
    clearInterval(intervalId);
    intervalId = null;
    const btn = document.getElementById("toggleBtn");
    btn.textContent = "Iniciar";
    btn.className = "btn-start";
  }

  roundDurationSeconds = total;
  secondsLeft = roundDurationSeconds;
  render();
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
  getAudioContext(); // Desbloquea el audio al interactuar con el reloj
  const btn = document.getElementById("toggleBtn");

  if (intervalId) {
    clearInterval(intervalId);
    intervalId = null;
    btn.textContent = "Iniciar";
    btn.className = "btn-start";
  } else {
    if (secondsLeft <= 0) {
      secondsLeft = roundDurationSeconds;
    }
    btn.textContent = "Pausar";
    btn.className = "btn-pause";
    intervalId = setInterval(() => {
      if (secondsLeft > 1) {
        secondsLeft -= 1;
        render();
      } else {
        secondsLeft = 0;
        render();
        clearInterval(intervalId);
        intervalId = null;
        btn.textContent = "Iniciar";
        btn.className = "btn-start";
        ringEndOfRoundBell();
      }
    }, 1000);
  }
}

function resetTimer() {
  if (intervalId) {
    clearInterval(intervalId);
    intervalId = null;
  }
  secondsLeft = roundDurationSeconds;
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

render();
