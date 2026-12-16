import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


BACKEND_ID = os.environ.get("BACKEND_ID", "backend-unknown")

PRESENSI_DATA = [
    {
        "kode_kelas": "JARKOM-2-DEMO",
        "mata_kuliah": "Jaringan Komputer 2",
        "status": "simulasi",
    }
]


class PresensiHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def send_json(self, status_code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Backend-ID", BACKEND_ID)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self.send_json(200, {"status": "ok", "backend_id": BACKEND_ID})
            return

        if self.path == "/api/presensi":
            self.send_json(
                200,
                {
                    "mode": "mock",
                    "persisted": False,
                    "backend_id": BACKEND_ID,
                    "data": PRESENSI_DATA,
                },
            )
            return

        if self.path == "/":
            self.send_json(
                200,
                {
                    "service": "API Presensi Kampus (simulasi)",
                    "backend_id": BACKEND_ID,
                    "endpoints": ["GET /health", "GET /api/presensi", "POST /api/presensi"],
                    "persisted": False,
                },
            )
            return

        self.send_json(404, {"error": "not_found", "backend_id": BACKEND_ID})

    def do_POST(self):
        if self.path != "/api/presensi":
            self.send_json(404, {"error": "not_found", "backend_id": BACKEND_ID})
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self.send_json(400, {"error": "invalid_content_length", "backend_id": BACKEND_ID})
            return

        if content_length < 0 or content_length > 4096:
            self.send_json(413, {"error": "payload_too_large", "backend_id": BACKEND_ID})
            return

        raw_body = self.rfile.read(content_length)
        try:
            submitted_data = json.loads(raw_body.decode("utf-8")) if raw_body else {}
        except (UnicodeDecodeError, json.JSONDecodeError):
            self.send_json(400, {"error": "invalid_json", "backend_id": BACKEND_ID})
            return

        # This endpoint deliberately accepts only synthetic demonstration data.
        # Nothing is written to disk or a database.
        self.send_json(
            202,
            {
                "result": "simulated",
                "persisted": False,
                "backend_id": BACKEND_ID,
                "received_fields": sorted(submitted_data.keys()) if isinstance(submitted_data, dict) else [],
            },
        )

    def log_message(self, format_string, *args):
        super().log_message(format_string, *args)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8000), PresensiHandler)
    server.serve_forever()
