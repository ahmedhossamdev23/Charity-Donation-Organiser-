# Kindred — Python Charity Donation Drive Organiser

A complete Flask website inspired by the clean, modern Kindred-style dashboard. Built from scratch with Python, Flask, SQLite, HTML, CSS and pytest.

## Features
- Dashboard with active-drive, pledged-item, received-item and target statistics.
- Browse, search and filter donation drives.
- Create drives with multiple requested items and quantity targets.
- Drive details with requested item progress.
- Donors can pledge physical items.
- Over-pledging is rejected.
- Volunteer desk confirms physical items as received.
- Pledges can be cancelled while pending.
- Received progress counts confirmed items only.
- SQLite database stored locally in `instance/kindred.sqlite`.

## Requirements
- Python 3.10 or newer
- pip

## Run on Windows PowerShell

Open a terminal in this project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser.

If PowerShell blocks activation, run this once in the same terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Run the Python tests

In another terminal (or stop the server with Ctrl+C first):

```powershell
pytest
```

For a more detailed report:
```powershell
pytest -v
```

## Project structure

```text
kindred-python-charity/
├── app.py
├── requirements.txt
├── pytest.ini
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── drives.html
│   ├── create_drive.html
│   ├── drive_detail.html
│   ├── pledges.html
│   ├── volunteer.html
│   └── _drive_card.html
├── static/
│   ├── css/style.css
│   └── js/site.js
└── tests/
    ├── conftest.py
    └── test_app.py
```

## Demo data and safety
The application seeds fictional demo drives and donor names. Use test data only. It does not accept money, process payments, or connect to an external database. SQLite is a local file used by the Flask application for this classroom project.

## Reset local demo database
Stop the app, then delete `instance/kindred.sqlite`. Start the app again and the sample data will be seeded.


## Live Demo

Donnors is deployed and publicly accessible:

https://ahmedhossam23.pythonanywhere.com/

**Hosting:** PythonAnywhere  
**Framework:** Flask  
**Database:** SQLite  
**Purpose:** University Agile Software Engineering project. Uses demonstration data only.
