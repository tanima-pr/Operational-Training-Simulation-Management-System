# System Design Overview

**Project:** Operational Training Simulation Management System  
**Version:** 1.2  
**Status:** Portfolio prototype design

## 1. Purpose

Describe the structure of the local demonstration application that supports the fictional training-session workflow. The design is intentionally small and uses synthetic data.

## 2. Logical components

| Component | Responsibility |
|---|---|
| Browser interface (`web/index.html`) | Displays session state, control actions, event history and activity log. Sends user actions to the local service. |
| HTTP interface (`web_app.py`) | Serves the browser page and handles state, action, event, reset and CSV-export requests. |
| Simulation service (`SimulationService`) | Applies session actions, validates event types, prepares dashboard data and creates CSV output. |
| Session model (`simulation.py`) | Enforces the Ready, Running, Paused and Ended state transitions; creates event and activity records. |
| Automated tests | Verify state rules, pause behaviour, history preservation, audit records and service-level responses. |

## 3. Main interaction flow

1. The browser requests the current state from `GET /api/state`.
2. An instructor selects a control. The browser sends `POST /api/action` with the selected action.
3. The service invokes the session model. The model validates the transition and records the state change.
4. The service returns a refreshed snapshot for the browser to render.
5. A sample event is requested through `POST /api/event`. The session model records it only when the state is Running.
6. Event records can be downloaded through `GET /export/events.csv`.

## 4. Interface endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Load dashboard |
| GET | `/api/state` | Return current session snapshot |
| POST | `/api/action` | Start, pause, resume or end the session |
| POST | `/api/event` | Attempt to create a synthetic event |
| POST | `/api/reset` | Start a new in-memory demonstration session |
| GET | `/export/events.csv` | Download current event history |

## 5. State model

- Ready → Running: Start
- Running → Paused: Pause
- Paused → Running: Resume
- Running → Ended: End
- Paused → Ended: End

All other transitions are rejected. Event creation is permitted only in Running. The existing session ID and event history are retained when a paused session is resumed.

## 6. Data records

**Event record:** event ID, session ID, event type and UTC timestamp.  
**Activity record:** session ID, actor, action, previous state, new state and UTC timestamp.

## 7. Design constraints and limitations

- The service stores one session in memory; no database is configured.
- The local server binds to `127.0.0.1` and is for a single-user demonstration.
- There is no authentication, authorisation, vendor integration or deployment pipeline.
- The prototype does not simulate real air traffic, radar, aircraft, navigation or operational controller workflows.
- The interface and API are illustrative and are not suitable for operational use.

## 8. Traceability

The dashboard and service support BR-02, BR-03, BR-06, BR-08 and BR-09. The pause control and event-generation rule are verified by test cases TC-02, TC-03 and TC-05 in the project test register. The automated service tests provide additional implementation-level checks.
