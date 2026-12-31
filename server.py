"""
Lightweight local server for TRAVRoX // NAVI HQ.
Serves index.html, boss portrait, and live status.json updates with zero external dependencies.

Run:
    python server.py
Then open:
    http://127.0.0.1:8787
Update any agent from any script/AI agent via POST /api/agent or by editing status.json!
"""
import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
STATUS_PATH = os.path.join(ROOT, "status.json")
PORT = int(os.environ.get("NAVI_HQ_PORT", "8787"))


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        if self.path.split("?", 1)[0] == "/api/status":
            with open(STATUS_PATH, "rb") as f:
                data = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        super().do_GET()

    def do_POST(self):
        route = self.path.split("?", 1)[0]
        if route not in ("/api/agent", "/api/boss"):
            self.send_error(404, "Unknown endpoint")
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8"))
        except Exception as e:
            self.send_error(400, f"Invalid JSON: {e}")
            return

        with open(STATUS_PATH, "r", encoding="utf-8") as f:
            state = json.load(f)

        if route == "/api/boss":
            for k in ("name", "role", "state", "message"):
                if k in payload:
                    state["boss"][k] = payload[k]
        else:
            agent_id = payload.get("id")
            matched = next((a for a in state["agents"] if a["id"] == agent_id), None)
            if not matched:
                self.send_error(404, f"Agent not found: {agent_id}")
                return
            for k in ("state", "task", "progress", "role", "station"):
                if k in payload:
                    matched[k] = payload[k]

        with open(STATUS_PATH, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)

        out = json.dumps(state).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, fmt, *args):
        pass  # Keep console clean


if __name__ == "__main__":
    print(f"TRAVRoX // NAVI HQ running at http://127.0.0.1:{PORT}")
    print("Editing status.json or POSTing /api/agent updates the pixel floor live.")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
