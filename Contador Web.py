import http.server
import socketserver
import webbrowser

PORT = 8000

HTML_PAGE = """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Marcador Karate Full Contact</title>
  <style>
    * { box-sizing: border-box; font-family: Arial, sans-serif; }
    body {
      margin: 0;
      background: #111418;
      color: #f3f4f6;
      display: flex;
      flex-direction: column;
      min-height: 100vh;
      padding: 16px;
      gap: 16px;
    }
    header {
      background: #1c222b;
      padding: 14px 20px;
      border-radius: 12px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
    }
    .round-box { display: flex; align-items: center; gap: 10px; font-size: 1.1rem; }
    .timer-box { display: flex; align-items: center; gap: 12px; }
    .timer {
      font-size: 2.4rem;
      font-weight: bold;
      font-variant-numeric: tabular-nums;
      background: #0d1015;
      padding: 6px 16px;
      border-radius: 8px;
      border: 1px solid #2d3748;
    }
    button {
      cursor: pointer;
      border: none;
      border-radius: 8px;
      padding: 10px 14px;
      font-size: 1rem;
      font-weight: bold;
      color: #fff;
      background: #374151;
    }
    button:hover { filter: brightness(1.12); }
    .btn-start { background: #16a34a; }
    .btn-pause { background: #d97706; }
    .btn-reset { background: #4b5563; }

    .board {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;
      flex: 1;
    }
    @media (max-width: 768px) {
      .board { grid-template-columns: 1fr; }
    }
    .corner {
      border-radius: 14px;
      padding: 20px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 16px;
      border: 2px solid transparent;
    }
    .red { background: #2a1215; border-color: #dc2626; }
    .blue { background: #101d30; border-color: #2563eb; }
    .corner-header { display: flex; justify-content: space-between; align-items: center; }
    .corner-title { font-size: 1.4rem; font-weight: bold; }
    .score { font-size: 5rem; font-weight: bold; text-align: center; margin: 8px 0; }
    .controls { display: flex; flex-wrap: wrap; gap: 10px; justify-content: center; }
    .red .btn-plus { background: #dc2626; }
    .blue .btn-plus { background: #2563eb; }
    .fouls {
      background: rgba(0, 0, 0, 0.3);
      padding: 12px;
      border-radius: 10px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
    }
    .footer-actions { display: flex; justify-content: flex-end; gap: 10px; flex-wrap: wrap; }
    .btn-danger { background: #991b1b; }
  </style>
</head>
<body>
  <header>
    <div class="round-box">
      <span>Round:</span>
      <button onclick="changeRound(-1)">-</button>
      <strong id="round">1</strong>
      <button onclick="changeRound(1)">+</button>
    </div>

    <div class="timer-box">
      <div class="timer" id="timer">02:00</div>
      <button class="btn-start" id="toggleBtn" onclick="toggleTimer()">Iniciar</button>
      <button class="btn-reset" onclick="resetTimer()">Reiniciar reloj</button>
    </div>
  </header>

  <main class="board">
    <section class="corner red">
      <div class="corner-header">
        <span class="corner-title">ROJO (AKA)</span>
      </div>
      <div class="score" id="score-red">0</div>
      <div class="controls">
        <button class="btn-plus" onclick="addScore('red', 1)">+1</button>
        <button class="btn-plus" onclick="addScore('red', 2)">+2</button>
        <button class="btn-plus" onclick="addScore('red', 3)">+3</button>
        <button onclick="addScore('red', -1)">-1</button>
        <button class="btn-reset" onclick="resetScore('red')">Reiniciar puntos</button>
      </div>
      <div class="fouls">
        <span>Faltas / Avisos: <strong id="fouls-red">0</strong></span>
        <div>
          <button onclick="addFoul('red', 1)">+ Falta</button>
          <button onclick="addFoul('red', -1)">-1</button>
        </div>
      </div>
    </section>

    <section class="corner blue">
      <div class="corner-header">
        <span class="corner-title">AZUL (AO)</span>
      </div>
      <div class="score" id="score-blue">0</div>
      <div class="controls">
        <button class="btn-plus" onclick="addScore('blue', 1)">+1</button>
        <button class="btn-plus" onclick="addScore('blue', 2)">+2</button>
        <button class="btn-plus" onclick="addScore('blue', 3)">+3</button>
        <button onclick="addScore('blue', -1)">-1</button>
        <button class="btn-reset" onclick="resetScore('blue')">Reiniciar puntos</button>
      </div>
      <div class="fouls">
        <span>Faltas / Avisos: <strong id="fouls-blue">0</strong></span>
        <div>
          <button onclick="addFoul('blue', 1)">+ Falta</button>
          <button onclick="addFoul('blue', -1)">-1</button>
        </div>
      </div>
    </section>
  </main>

  <div class="footer-actions">
    <button class="btn-reset" onclick="resetScores()">Reiniciar ambos marcadores</button>
    <button class="btn-danger" onclick="resetMatch()">Nuevo combate (reiniciar todo)</button>
  </div>

  <script>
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

    render();
  </script>
</body>
</html>
"""


class KarateHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = HTML_PAGE.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        return


def main():
    with socketserver.TCPServer(("127.0.0.1", PORT), KarateHandler) as httpd:
        url = f"http://127.0.0.1:{PORT}"
        print(f"Servidor local activo en {url} (Ctrl+C para detener)")
        webbrowser.open(url)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServidor detenido.")


if __name__ == "__main__":
    main()