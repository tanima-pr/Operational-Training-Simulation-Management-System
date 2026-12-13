# Operational Training Simulation Management System

**Portfolio case study – Business Analysis & Systems Testing**

This is a self-directed educational case study using a fictional training centre and synthetic data. It is not a NAV CANADA project, an air traffic control system or a live aviation simulation.

## Project contents
- `01_Business_Requirements/` – Business Requirements Document and Functional Requirements Specification.
- `04_System_Design/` – System design overview for the local prototype.
- `05_Testing_and_Acceptance/` – Requirements traceability, test cases, defect/change registers and test execution report.
- `08_Prototype/` – Python session model, browser dashboard and automated tests.
- `09_Portfolio_Presentation/` – Presentation outline.

## Run the working interface
1. Open a terminal in `08_Prototype`.
2. Run `python web_app.py`.
3. Open `http://127.0.0.1:8000` in a browser.
4. Demonstrate Start → Generate Event → Pause → attempt Generate Event → Resume → Generate Event → End.
5. Export the event history as CSV.
6. Stop the server with `Ctrl+C`.

## Run automated tests
From the `08_Prototype` folder:

```bash
python -m unittest -v
```

Record the actual result and date in the test execution report after running the tests in your own environment.

## Important limitations
The prototype stores data in memory, has no authentication or database, and is intended for local demonstration only. It has no vendor, air traffic, radar, navigation or production-system integration. Do not present hypothetical stakeholder feedback, vendor coordination or operational experience as real work experience.
