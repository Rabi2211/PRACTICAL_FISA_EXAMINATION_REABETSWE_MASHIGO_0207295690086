# Learner Success Desk

## Candidate
Reabetswe Mashigo — 0207295690086

## Run
From VS Code, open this folder and run:

```powershell
C:/Python315/python.exe app.py
```

The entry point is `app.py`. It opens the Tkinter desktop application and uses only local Python standard-library modules.

## Input to output sequence
1. Read `learners.csv` with `csv.DictReader`.
2. Trim text, validate IDs, integer marks, learner types and ISO dates.
3. Reject invalid records and store valid records in a list of Learner objects.
4. Calculate outcomes, fees, distinct programmes and follow-up dates.
5. Import valid records into SQLite once without duplicate IDs.
6. Display saved records in Tkinter and support Add, Find, Update, Delete and Refresh.
7. Generate `report.txt`, read it back, and create `backup.zip`.

## Foreseeable errors
- `not-a-mark` is not an integer: the import rejects it with a clear reason.
- A duplicate learner ID or database write failure: the GUI shows a friendly status message rather than crashing.

## Files
- `app.py` — entry point and Tkinter GUI/game
- `logic.py` — business rules, classes, CSV validation and calculations
- `database.py` — SQLite CRUD and rollback
- `offline_api.py` — source-only REST function examples
- `learners.csv` — original starter data
- `learner.db` — SQLite database
- `report.txt` — generated report
- `backup.zip` — report backup
- `README.md` — run and test notes

## Observed local checks
| Check | Expected | Actual |
|---|---|---|
| Valid calculation | 3 accepted, 2 PASS, 1 AT RISK, R1000.00 | Passed: 3 accepted, 2 PASS, 1 AT RISK, R1000.00 |
| Invalid import value | L104 rejected as “not-a-mark” | Passed: rejected with “Quiz mark must be a whole number” |
| GUI/database change | Add, update and delete affect SQLite | Passed: temporary TEST1 record was added, updated, deleted |
| Rollback | Intentional transaction failure rolls back | Passed: “Rollback completed” |
| Game | Win and loss are prevented from continuing without New Game | Implemented: correct guess shows win; no valid attempts shows loss |
| GUI launch | Tkinter window opens from VS Code | Passed: `app.py` started successfully |

## Git
Local Git evidence can be recorded with:

```powershell
git log --oneline
git status
```
