# TheoremLab AI — Mathematical Proof Workspace

A local educational prototype built with FastAPI, SQLite, HTML, CSS and JavaScript.

## Features
- User registration, login and logout (passwords are PBKDF2-HMAC-SHA256 hashed; sessions use HttpOnly cookies).
- Light and dark themes.
- Output-language selector: Lean 4 (default), Java, Python and C++.
- Generated output includes a mathematical proof outline, algorithm steps and Lean 4 proof-script candidates or Java/Python/C++ examples.
- Save proofs to a per-user SQLite library.
- Click **View proof** in Proof history to reopen the theorem, proof outline, algorithm, language and complete source code.
- Delete saved records and copy code.
- Model Performance dashboard with measured generation count, average latency, language/category usage, saved proofs and account totals.
- About Project documentation covering overview, objectives, architecture, technology stack, features and limitations.

## Run on Windows
Open PowerShell in the project root (the folder containing `requirements.txt`) and run:

```powershell
py -m pip install -r requirements.txt
py -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000. Register a username and password to use the private proof library.

## Important academic limitation
The current generator uses a small set of rule-based educational templates. The displayed code demonstrates examples or evaluates a formula; it is not a universal mathematical proof. This build generates Lean 4 scripts by default but does **not** invoke a Lean kernel or another formal proof checker; results remain **NOT FORMALLY VERIFIED**. Model Performance reports actual application usage/runtime metrics, not accuracy or precision/recall. A genuine theorem-verification module would need to be integrated separately before claiming formal correctness.

## Database
SQLite is created automatically at `data/theorems.db`. Back up this file to preserve accounts and saved proofs. The database is excluded from Git because it contains private user data; each clone creates its own local database.
