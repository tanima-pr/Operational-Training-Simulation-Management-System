"""Local browser interface for the fictional training-session case study."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
import csv
import io
import json
import uuid

from simulation import TrainingSession, State, InvalidTransition

HOST = "127.0.0.1"
PORT = 8000
WEB_DIR = Path(__file__).parent / "web"


class SimulationService:
    """Small in-memory service layer used by the local demonstration UI."""
    def __init__(self):
        self.reset()

    def reset(self):
        self.session = TrainingSession(f"SIM-{uuid.uuid4().hex[:8].upper()}")
        return self.snapshot()

    def action(self, action):
        actions = {
            "start": self.session.start,
            "pause": self.session.pause,
            "resume": self.session.resume,
            "end": self.session.end,
        }
        if action not in actions:
            raise ValueError("Unknown session action.")
        actions[action]()
        return self.snapshot()

    def add_event(self, event_type):
        allowed = {"RADIO_CALL", "SCENARIO_TRIGGER", "INSTRUCTOR_NOTE", "SYSTEM_MESSAGE"}
        if event_type not in allowed:
            raise ValueError("Select a supported demonstration event type.")
        created = self.session.generate_event(event_type)
        return {"created": created, "snapshot": self.snapshot()}

    def snapshot(self):
        state = self.session.state
        return {
            "session_id": self.session.session_id,
            "instructor": self.session.instructor,
            "state": state.value,
            "events": list(reversed(self.session.events)),
            "activity": list(reversed(self.session.activity)),
            "event_count": len(self.session.events),
            "controls": {
                "start": state == State.READY,
                "pause": state == State.RUNNING,
                "resume": state == State.PAUSED,
                "end": state in {State.RUNNING, State.PAUSED},
                "generate_event": state == State.RUNNING,
                "reset": True,
            },
        }

    def csv_export(self):
        output = io.StringIO()
        fields = ["event_id", "session_id", "event_type", "timestamp"]
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        writer.writerows(self.session.events)
        return output.getvalue()


service = SimulationService()


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type="application/json; charset=utf-8", extra=None):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        for key, value in (extra or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(data)

    def _json(self, status, payload):
        self._send(status, json.dumps(payload), extra={"X-Content-Type-Options": "nosniff"})

    def _read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length > 4096:
            raise ValueError("Request is too large.")
        raw = self.rfile.read(length) if length else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            index = WEB_DIR / "index.html"
            return self._send(200, index.read_text(encoding="utf-8"), "text/html; charset=utf-8")
        if path == "/api/state":
            return self._json(200, service.snapshot())
        if path == "/export/events.csv":
            csv_text = service.csv_export()
            return self._send(200, csv_text, "text/csv; charset=utf-8", {
                "Content-Disposition": 'attachment; filename="training_session_events.csv"'
            })
        return self._json(404, {"error": "Not found."})

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            payload = self._read_json()
            if path == "/api/action":
                result = service.action(str(payload.get("action", "")))
                return self._json(200, result)
            if path == "/api/event":
                result = service.add_event(str(payload.get("event_type", "")))
                return self._json(200, result)
            if path == "/api/reset":
                return self._json(200, service.reset())
            return self._json(404, {"error": "Not found."})
        except (InvalidTransition, ValueError, json.JSONDecodeError) as exc:
            return self._json(400, {"error": str(exc)})

    def log_message(self, fmt, *args):
        # Keep the terminal output concise during the local portfolio demo.
        pass


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Training Simulation Demo running at http://{HOST}:{PORT}")
    print("Local educational prototype only. Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping local demo...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
