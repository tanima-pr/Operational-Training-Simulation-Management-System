"""Local browser dashboard for the fictional training-session prototype.
Synthetic demonstration only. Run with: python3 web_app.py
"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
import csv
import io
import json
import threading
import uuid
import os

from simulation import TrainingSession, InvalidTransition


class SimulationService:
    """Small service layer used by the dashboard and its unit tests."""

    ALLOWED_EVENTS = {
        "RADIO_CALL",
        "SCENARIO_TRIGGER",
        "INSTRUCTOR_NOTE",
        "SYSTEM_NOTIFICATION",
        "SYSTEM_MESSAGE"
    }

    def __init__(self):
        self.session = TrainingSession(
            f"SIM-{uuid.uuid4().hex[:8].upper()}"
        )

    def snapshot(self):
        state = self.session.state.value

        return {
            "session_id": self.session.session_id,
            "state": state,
            "event_count": len(self.session.events),
            "controls": {
                "start": state == "Ready",
                "pause": state == "Running",
                "resume": state == "Paused",
                "end": state in ("Running", "Paused"),
                "generate_event": state == "Running"
            }
        }

    def action(self, name):
        actions = {
            "start": self.session.start,
            "pause": self.session.pause,
            "resume": self.session.resume,
            "end": self.session.end
        }

        if name not in actions:
            raise ValueError("Unknown session action")

        actions[name]()
        return self.snapshot()

    def add_event(self, event_type):
        if event_type not in self.ALLOWED_EVENTS:
            raise ValueError("Unsupported event type")

        created = self.session.generate_event(event_type)

        return {
            "created": created,
            "snapshot": self.snapshot()
        }

    def reset(self):
        self.session = TrainingSession(
            f"SIM-{uuid.uuid4().hex[:8].upper()}"
        )
        return self.snapshot()

    def csv_export(self):
        output = io.StringIO()
        fields = [
            "event_id",
            "session_id",
            "event_type",
            "timestamp"
        ]

        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        writer.writerows(self.session.events)

        return output.getvalue()


# Render-compatible hosting configuration
HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", "8000"))

LOCK = threading.RLock()

SESSION = TrainingSession(
    f"SIM-{uuid.uuid4().hex[:8].upper()}"
)


PAGE = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Training Session Control</title>

<style>
*{box-sizing:border-box}
body{margin:0;background:#f2f5f9;color:#1d2938;font:15px Arial,sans-serif}
.top{background:#173653;color:white;padding:24px max(5vw,20px)}
h1{margin:0 0 6px;font-size:24px}
.top p{margin:0;color:#d9e5ef;font-size:13px}
main{max-width:1080px;margin:26px auto;padding:0 18px}
.notice{background:#fff7df;border:1px solid #ead28b;padding:13px 16px;border-radius:8px;margin-bottom:18px;font-size:13px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.card{background:white;border:1px solid #e1e7ef;border-radius:10px;padding:20px;box-shadow:0 2px 8px #1b35500b}
h2{font-size:17px;margin:0 0 16px}
.line{display:flex;justify-content:space-between;align-items:center;gap:12px}
.small{font-size:12px;color:#68788b}
.badge{border-radius:20px;padding:7px 13px;background:#e8edf3;font-weight:bold}
.Running{background:#d9f3e4;color:#14623a}
.Paused{background:#fff0c2;color:#785300}
.Ended{background:#fce0e0;color:#8a2525}
.metrics{display:flex;gap:26px;margin:18px 0}
.metric strong{display:block;font-size:24px}
.metric span{font-size:11px;color:#68788b}
button,select{border:0;border-radius:7px;padding:10px 14px;margin:5px 5px 5px 0;font-weight:bold}
button{background:#1d5b8f;color:white;cursor:pointer}
button.secondary{background:#e8eef4;color:#20384d}
button:disabled{opacity:.4;cursor:not-allowed}
select{border:1px solid #ccd6e2;background:white;min-width:220px}
.scroll{max-height:280px;overflow:auto}
table{width:100%;border-collapse:collapse;font-size:12px}
td,th{text-align:left;padding:9px 7px;border-bottom:1px solid #edf0f4;vertical-align:top}
th{font-size:10px;color:#64748b;text-transform:uppercase}
.empty{color:#8290a0}
.full{grid-column:1/-1}
@media(max-width:700px){
.grid{grid-template-columns:1fr}
.full{grid-column:auto}
.line{align-items:flex-start;flex-direction:column}
}
</style>
</head>

<body>

<header class="top">
<h1>Training Session Control</h1>
<p>Fictional training-centre demonstration · Synthetic events only</p>
</header>

<main>

<div class="notice">
<b>Scope:</b> Educational prototype only.
Not connected to air traffic services, live aviation systems
or operational training equipment.
</div>

<div class="grid">

<section class="card">
<h2>Session overview</h2>

<div class="line">
<div>
<div class="small">SESSION IDENTIFIER</div>
<b id="sid">Loading…</b>
</div>
<span id="state" class="badge">Loading</span>
</div>

<div class="metrics">
<div class="metric">
<strong id="ec">0</strong>
<span>EVENTS RECORDED</span>
</div>

<div class="metric">
<strong id="ac">0</strong>
<span>ACTIVITY ENTRIES</span>
</div>
</div>

<button id="start" onclick="act('start')">Start</button>
<button id="pause" onclick="act('pause')">Pause</button>
<button id="resume" onclick="act('resume')">Resume</button>
<button id="end" onclick="act('end')">End</button>
<button class="secondary" onclick="resetSession()">New session</button>

<p id="msg" class="small" aria-live="polite">Ready.</p>
</section>


<section class="card">
<h2>Generate synthetic event</h2>

<p class="small">
Events can only be recorded while the session is Running.
</p>

<select id="etype">
<option>RADIO_CALL</option>
<option>SCENARIO_TRIGGER</option>
<option>INSTRUCTOR_NOTE</option>
<option>SYSTEM_NOTIFICATION</option>
</select>

<br>

<button id="gen" onclick="generateEvent()">Generate event</button>

<p class="small">
Pause the session and try generating an event.
The event count should not increase.
</p>
</section>


<section class="card">
<h2>Event history</h2>

<div class="scroll">
<table>
<thead>
<tr>
<th>Event ID</th>
<th>Type</th>
<th>Timestamp (UTC)</th>
</tr>
</thead>
<tbody id="events"></tbody>
</table>
</div>

<button class="secondary" onclick="location.href='/api/events.csv'">
Export events CSV
</button>
</section>


<section class="card">
<h2>Activity / audit log</h2>

<div class="scroll">
<table>
<thead>
<tr>
<th>Action</th>
<th>State change</th>
<th>Actor</th>
<th>Timestamp (UTC)</th>
</tr>
</thead>
<tbody id="activity"></tbody>
</table>
</div>
</section>

</div>
</main>


<script>

async function api(path,opts={}) {
    let r = await fetch(path, {
        headers: {'Content-Type':'application/json'},
        ...opts
    });

    let d = await r.json();

    if (!r.ok) {
        throw Error(d.error || 'Request failed');
    }

    return d;
}


function esc(s) {
    return String(s).replace(/[&<>"']/g,c=>({
        '&':'&amp;',
        '<':'&lt;',
        '>':'&gt;',
        '"':'&quot;',
        "'":'&#39;'
    }[c]));
}


async function refresh() {
    let s = await api('/api/state');

    sid.textContent = s.session_id;
    state.textContent = s.state;
    state.className = 'badge ' + s.state;

    ec.textContent = s.events.length;
    ac.textContent = s.activity.length;

    for (let [id,on] of Object.entries({
        start: s.state === 'Ready',
        pause: s.state === 'Running',
        resume: s.state === 'Paused',
        end: ['Running','Paused'].includes(s.state)
    })) {
        document.getElementById(id).disabled = !on;
    }

    gen.disabled = s.state !== 'Running';

    events.innerHTML = s.events.length
        ? s.events.slice().reverse().map(e =>
            `<tr>
                <td>${esc(e.event_id)}</td>
                <td>${esc(e.event_type)}</td>
                <td>${esc(e.timestamp)}</td>
            </tr>`
        ).join('')
        : '<tr><td colspan="3" class="empty">No events recorded.</td></tr>';

    activity.innerHTML = s.activity.length
        ? s.activity.slice().reverse().map(a =>
            `<tr>
                <td>${esc(a.action)}</td>
                <td>${esc(a.old_state)} → ${esc(a.new_state)}</td>
                <td>${esc(a.actor)}</td>
                <td>${esc(a.timestamp)}</td>
            </tr>`
        ).join('')
        : '<tr><td colspan="4" class="empty">No activity recorded.</td></tr>';
}


async function act(a) {
    try {
        let r = await api('/api/action', {
            method:'POST',
            body:JSON.stringify({action:a})
        });

        msg.textContent = r.message;
        await refresh();

    } catch(e) {
        msg.textContent = e.message;
    }
}


async function generateEvent() {
    try {
        let r = await api('/api/event', {
            method:'POST',
            body:JSON.stringify({event_type:etype.value})
        });

        msg.textContent = r.message;
        await refresh();

    } catch(e) {
        msg.textContent = e.message;
    }
}


async function resetSession() {
    if (!confirm(
        'Start a new session? The current session will no longer appear in this dashboard.'
    )) return;

    try {
        await api('/api/reset', {
            method:'POST',
            body:'{}'
        });

        msg.textContent = 'New session created.';
        await refresh();

    } catch(e) {
        msg.textContent = e.message;
    }
}


refresh().catch(e => msg.textContent = e.message);

setInterval(() => refresh().catch(() => {}), 3000);

</script>

</body>
</html>'''


def snapshot():
    return {
        "session_id": SESSION.session_id,
        "state": SESSION.state.value,
        "events": SESSION.events,
        "activity": SESSION.activity
    }


class Handler(BaseHTTPRequestHandler):

    def reply(self, code, data):
        body = json.dumps(data).encode()

        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

        self.wfile.write(body)


    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/":
            body = PAGE.encode()

            self.send_response(200)
            self.send_header(
                "Content-Type",
                "text/html; charset=utf-8"
            )
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()

            self.wfile.write(body)

        elif path == "/api/state":
            with LOCK:
                self.reply(200, snapshot())

        elif path == "/api/events.csv":
            with LOCK:
                out = io.StringIO()

                fields = [
                    "event_id",
                    "session_id",
                    "event_type",
                    "timestamp"
                ]

                w = csv.DictWriter(out, fieldnames=fields)
                w.writeheader()
                w.writerows(SESSION.events)

                body = out.getvalue().encode()

            self.send_response(200)
            self.send_header("Content-Type", "text/csv")
            self.send_header(
                "Content-Disposition",
                'attachment; filename="session_events.csv"'
            )
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()

            self.wfile.write(body)

        else:
            self.reply(404, {"error": "Not found"})


    def do_POST(self):
        global SESSION

        try:
            data = json.loads(
                self.rfile.read(
                    int(self.headers.get("Content-Length", 0))
                ) or b"{}"
            )

        except json.JSONDecodeError:
            self.reply(400, {"error": "Invalid JSON request."})
            return

        with LOCK:
            try:
                path = urlparse(self.path).path

                if path == "/api/action":

                    action = data.get("action")

                    actions = {
                        "start": SESSION.start,
                        "pause": SESSION.pause,
                        "resume": SESSION.resume,
                        "end": SESSION.end
                    }

                    if action not in actions:
                        self.reply(
                            400,
                            {"error": "Unknown session action."}
                        )
                        return

                    actions[action]()

                    self.reply(
                        200,
                        {
                            "message": f"Session {action} action accepted.",
                            **snapshot()
                        }
                    )

                elif path == "/api/event":

                    kind = data.get("event_type", "RADIO_CALL")

                    if kind not in {
                        "RADIO_CALL",
                        "SCENARIO_TRIGGER",
                        "INSTRUCTOR_NOTE",
                        "SYSTEM_NOTIFICATION"
                    }:
                        self.reply(
                            400,
                            {"error": "Unsupported event type."}
                        )
                        return

                    if not SESSION.generate_event(kind):
                        self.reply(
                            409,
                            {
                                "error": "Event not created: session must be Running."
                            }
                        )
                        return

                    self.reply(
                        200,
                        {
                            "message": "Synthetic event recorded.",
                            **snapshot()
                        }
                    )

                elif path == "/api/reset":

                    SESSION = TrainingSession(
                        f"SIM-{uuid.uuid4().hex[:8].upper()}"
                    )

                    self.reply(
                        200,
                        {
                            "message": "New session created.",
                            **snapshot()
                        }
                    )

                else:
                    self.reply(404, {"error": "Not found"})

            except InvalidTransition as exc:
                self.reply(409, {"error": str(exc)})

            except Exception as exc:
                self.reply(
                    500,
                    {"error": f"Application error: {exc}"}
                )


    def log_message(self, fmt, *args):
        print(
            "[%s] %s" % (
                self.log_date_time_string(),
                fmt % args
            )
        )


if __name__ == "__main__":

    print(
        f"Training Session Control running at http://{HOST}:{PORT}"
    )

    print("Press Control-C to stop the local server.")

    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()