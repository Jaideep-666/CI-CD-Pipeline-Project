from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import os


class AppHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            body = Path(__file__).with_name("index.html").read_bytes()
            self.respond(200, "text/html; charset=utf-8", body)
        elif self.path == "/health":
            body = json.dumps({"status": "ok", "service": "campus-status"}).encode()
            self.respond(200, "application/json", body)
        else:
            self.respond(404, "text/plain", b"Not found\n")

    def respond(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    print(f"Campus Status listening on port {port}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), AppHandler).serve_forever()
