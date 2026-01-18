from __future__ import annotations

from datetime import timedelta, date
from typing import Optional

from rich.console import Console
from rich.table import Table
from rich.text import Text

from habit_tracker.db import connect
from habit_tracker.utils import today, iso, parse_iso_date

console = Console()


def add_habit(name: str) -> None:
    name = name.strip()
    if not name:
        raise ValueError("Habit name cannot be empty.")
    with connect() as conn:
        conn.execute(
            "INSERT INTO habits(name, created_at, is_active) VALUES (?, ?, 1)",
            (name, iso(today())),
        )


def set_active(habit_id: int, active: bool) -> None:
    with connect() as conn:
        cur = conn.execute("UPDATE habits SET is_active=? WHERE id=?", (1 if active else 0, habit_id))
        if cur.rowcount == 0:
            raise ValueError(f"No habit found with id {habit_id}.")


def mark_done(habit_id: int, date_str: Optional[str]) -> None:
    d = today() if date_str is None else parse_iso_date(date_str)
    with connect() as conn:
        # ensure habit exists
        row = conn.execute("SELECT id FROM habits WHERE id=?", (habit_id,)).fetchone()
        if not row:
            raise ValueError(f"No habit found with id {habit_id}.")

        conn.execute(
            "INSERT OR IGNORE INTO habit_logs(habit_id, done_date) VALUES (?, ?)",
            (habit_id, iso(d)),
        )


def unmark_done(habit_id: int, date_str: Optional[str]) -> None:
    d = today() if date_str is None else parse_iso_date(date_str)
    with connect() as conn:
        cur = conn.execute(
            "DELETE FROM habit_logs WHERE habit_id=? AND done_date=?",
            (habit_id, iso(d)),
        )
        if cur.rowcount == 0:
            raise ValueError("Nothing to remove (it wasn't marked done for that date).")


def _fetch_done_dates(habit_id: int) -> set[date]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT done_date FROM habit_logs WHERE habit_id=? ORDER BY done_date ASC",
            (habit_id,),
        ).fetchall()
    return {parse_iso_date(r["done_date"]) for r in rows}


def current_streak(habit_id: int, ref: Optional[date] = None) -> int:
    ref = ref or today()
    done = _fetch_done_dates(habit_id)
    # If not done today, streak can still be running if done yesterday.
    cursor = ref if ref in done else (ref - timedelta(days=1))
    streak = 0
    while cursor in done:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def last_done_date(habit_id: int) -> Optional[date]:
    with connect() as conn:
        row = conn.execute(
            "SELECT done_date FROM habit_logs WHERE habit_id=? ORDER BY done_date DESC LIMIT 1",
            (habit_id,),
        ).fetchone()
    if not row:
        return None
    return parse_iso_date(row["done_date"])


def list_habits() -> None:
    with connect() as conn:
        habits = conn.execute(
            "SELECT id, name, created_at, is_active FROM habits ORDER BY is_active DESC, id ASC"
        ).fetchall()

    if not habits:
        console.print("[yellow]No habits yet.[/] Try: [bold]python -m habit_tracker.main add \"Drink water\"[/]")
        return

    table = Table(title="Your Habits", header_style="bold cyan")
    table.add_column("ID", justify="right", style="bold")
    table.add_column("Name")
    table.add_column("Active", justify="center")
    table.add_column("Created")
    table.add_column("Streak", justify="right")
    table.add_column("Last Done", justify="center")

    for h in habits:
        hid = int(h["id"])
        streak = current_streak(hid)
        last_done = last_done_date(hid)
        active = "✅" if int(h["is_active"]) == 1 else "⏸️"
        name = h["name"]
        if int(h["is_active"]) == 0:
            name = Text(name, style="dim")

        table.add_row(
            str(hid),
            name,
            active,
            h["created_at"],
            str(streak),
            iso(last_done) if last_done else "—",
        )

    console.print(table)
