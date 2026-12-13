# Local training-session prototype

This is a small educational prototype for a fictional training centre. It is not an aviation simulator.

## Requirements
- Python 3.9 or newer
- No third-party packages required

## Launch the browser interface
1. Open a terminal in this folder (`08_Prototype`).
2. Run `python web_app.py`.
3. Open `http://127.0.0.1:8000` in your browser.
4. Use Start, Generate Event, Pause, Resume and End to demonstrate the workflow.
5. Select **Export event history** to download a CSV file.
6. Press `Ctrl+C` in the terminal to stop the local server.

## Run automated tests
```bash
python -m unittest -v
```

## Demonstrated behaviour
- Browser-based session dashboard.
- Ready, Running, Paused and Ended states.
- Start, pause, resume and end controls.
- Synthetic event generation, enabled only while Running.
- Event history and timestamped activity log.
- Invalid state transitions are rejected with a clear message.
- CSV export of event history.

## Limitations and safe use
- Data is synthetic and held in memory; restarting the app clears it.
- The server binds to `127.0.0.1` and is intended for local demonstration only.
- There is no authentication, persistent database, vendor connection or operational integration.
- This is not an air traffic control or operational training system.
