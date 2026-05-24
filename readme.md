# Spendly — Flask Expense Tracker

A clean, dark-themed expense tracker built with Flask and SQLite.

## Features
- Add, edit, delete expenses
- 8 categories (Food, Transport, Shopping, Health, Entertainment, Bills, Education, Other)
- Live category filtering
- Category breakdown with progress bars
- Monthly & all-time stats
- SQLite database (no setup needed)

## Setup & Run

```bash
cd expense_tracker
pip install -r requirements.txt
python app.py
```

Then open: http://localhost:5050

## Project Structure
```
expense_tracker/
├── app.py              # Flask app + routes
├── requirements.txt
├── expenses.db         # Auto-created SQLite DB
└── templates/
    ├── index.html      # Main dashboard
    └── edit.html       # Edit expense page
```

## Database Schema
```sql
CREATE TABLE expenses (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    title    TEXT NOT NULL,
    amount   REAL NOT NULL,
    category TEXT NOT NULL,
    date     TEXT NOT NULL,
    note     TEXT
);
```