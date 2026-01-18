# Habit Tracker (SQLite + Pretty CLI)

A small habit tracker app you run from the command line to create habits, mark them done, track streaks, and view weekly summaries.

Built with:
- **Python 3.12+**
- **SQLite** (via `sqlite3`, no external DB needed)
- **Rich** (pretty tables in the terminal)

---

## Features

- Add habits
- List habits with **ID**, **streak**, and **last done**
- Mark habits as done (today or any date)
- Undo a completion
- Weekly summary table (Mon → Sun)
- Activate / deactivate habits (pause without deleting history)
- Local storage in `habits.db`

---

## Requirements

- Python **3.12+**

---

## Installation

```bash
pip install -r requirements.txt
