# Operational Training Simulation Management System

A self-directed Business Analysis and Systems Testing portfolio project demonstrating requirements analysis, system design, prototyping, testing, and documentation.

## Live Demo

**Try the application:** https://training-simulation-demo.onrender.com

The live prototype demonstrates the training session lifecycle, including session controls, event generation, activity tracking and CSV export.

*Note: The demo runs on Render's free instance and may take a little longer to load after inactivity.* 

## Project Contents

- `01_Business_Requirements/` – Business Requirements and Functional Requirements.
- `04_System_Design/` – System Design Overview.
- `05_Testing_and_Acceptance/` – Requirements traceability, testing, change registers, and test execution reports.
- `08_Prototype/` – Python training-session prototype, browser dashboard, and automated tests.
- `09_Portfolio_Presentation/` – Portfolio presentation outline.

## Running the Prototype

From the project root, run `cd 08_Prototype` followed by `python3 web_app.py`.

Open `http://127.0.0.1:8000` in your browser.

## Running Automated Tests

From the project root, run `python3 -m unittest discover -s 08_Prototype -v`.

Latest test result: **19 tests passed**.

## Project Scope

This is an educational demonstration using synthetic data only. It is not an aviation simulator and is not connected to live aviation systems.

## Application Screenshots

The prototype demonstrates the complete training session lifecycle, including event generation, session controls and activity tracking.

### 1. Dashboard
![Training Session Dashboard](08_Prototype/screenshots/dashboard.png)

### 2. Running Session
![Running Session](08_Prototype/screenshots/running-session.png)

### 3. Paused Session
![Paused Session](08_Prototype/screenshots/paused-session.png)

### 4. Ended Session
![Ended Session](08_Prototype/screenshots/ended-session.png)
