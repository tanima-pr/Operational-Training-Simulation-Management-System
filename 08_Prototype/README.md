# Local training-session prototype

Educational demonstration using synthetic data only. It is not an aviation simulator and is not connected to live aviation systems.

## Run the browser dashboard
1. Open Terminal.
2. Change into this folder: `cd ~/Documents/ATS_Training_Simulation_BA_Project/08_Prototype`
3. Start the local server: `python3 web_app.py`
4. Open `http://127.0.0.1:8000` in a browser.
5. Keep Terminal open while using the dashboard. Press Control-C in Terminal to stop it.

## Run the automated tests
`python3 -m unittest -v`

## Run the command-line demonstration
`python3 simulation.py`

The dashboard supports session start/pause/resume/end, synthetic event creation, event history, activity logging, new sessions and CSV export. No third-party Python packages are required.
