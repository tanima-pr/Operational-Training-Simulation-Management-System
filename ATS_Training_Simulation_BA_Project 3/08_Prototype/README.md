# Local training-session prototype

Educational prototype using synthetic data only. It is not an aviation simulator and has no live aviation integration.

## Run the demonstration
```bash
python simulation.py
```

## Run automated tests
```bash
python -m unittest -v
```

The current automated test suite contains 12 checks covering session lifecycle, pause/resume, event creation, history preservation, invalid transitions and audit fields. The latest recorded run passed all 12 tests. See `05_Testing_and_Acceptance/Test_Execution_Report_v1.0.docx`.
