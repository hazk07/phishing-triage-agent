"""Web page for the agent. Run: python app.py, then open http://127.0.0.1:8000"""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import agent

PAGE = Path(__file__).parent / "index.html"
PORT = 8000
MAX_CHARS = 5000


class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, kind="application/json"):
        data = body.encode() if isinstance(body, str) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def local_request(self):
        # Stops other websites from using your key through your browser.
        port = self.server.server_address[1]
        return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def do_GET(self):
        if self.path == "/" and self.local_request():
            self.send(200, PAGE.read_text(encoding="utf-8"), "text/html")
        else:
            self.send(404, {"error": "Not found"})

    def do_POST(self):
        if self.path != "/check" or not self.local_request() \
                or self.headers.get("Content-Type") != "application/json":
            return self.send(404, {"error": "Not found"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= MAX_CHARS * 12:
                raise ValueError
            message = json.loads(self.rfile.read(length))["message"]
            if not isinstance(message, str) or not 0 < len(message) <= MAX_CHARS:
                raise ValueError
        except (ValueError, KeyError, TypeError):
            return self.send(400, {"error": f"Send a message of up to {MAX_CHARS} characters."})
        checks_run = []
        try:
            result = agent.triage(message, log=lambda line: checks_run.append(
                line.strip().removeprefix("checking: ")))
        except (RuntimeError, OSError, KeyError, IndexError) as error:
            print(f"Error: {error}")
            return self.send(502, {"error": "See the terminal for details."})
        self.send(200, {**result, "checks": checks_run})


def main():
    agent.load_env()
    if not os.environ.get("GEMINI_API_KEY"):
        sys.exit("Add GEMINI_API_KEY to a .env file (see .env.example).")
    print(f"Open http://127.0.0.1:{PORT} in your browser. Press Ctrl+C to stop.")
    try:
        ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
