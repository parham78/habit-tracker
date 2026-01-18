from __future__ import annotations

from datetime import date
from typing import Optional

from rich.console import Console
from rich.table import Table

from habit_tracker.db import connect
from habit_tracker.utils import today, parse_iso_date, week_bounds, WeekView, iso


console = Console()


def weekly_summary(date_str: Optional[str]) -> None:
    ref = today() if date_str is None else parse_iso_date(date_str)
    start, end = week_bounds(ref)
    week = WeekView(start=start, end=end)

    with connect() as conn:
        habits = conn.execute(
            "SELECT id, name, is_active FROM habits WHERE is_active=1 ORDER BY id ASC"
        ).fetchall()

        if not habits:
            console.print("[yellow]No active habits to summarize.[/]")
            return

        # Get all logs in the week for active habits
        logs = conn.execute(
            """
            SELECT habit_id, done_date
            FROM habit_logs
            WHERE done_date BETWEEN ? AND ?
            """,
            (iso(start), iso(end)),
        ).fetchall()

    done_map: dict[int, set[str]] = {}
    for r in logs:
        done_map.setdefault(int(r["habit_id"]), set()).add(r["done_date"])

    title = f"Weekly Summary ({iso(start)} → {iso(end)})"
    table = Table(title=title, header_style="bold magenta")
    table.add_column("Habit", style="bold")
    for lab in week.labels:
        table.add_column(lab, justify="center")
    table.add_column("Done", justify="right")

    for h in habits:
        hid = int(h["id"])
        name = h["name"]
        done_dates = done_map.get(hid, set())

        checks = []
        count = 0
        for d in week.days:
            s = iso(d)
            if s in done_dates:
                checks.append("✅")
                count += 1
            else:
                checks.append("·")

        table.add_row(name, *checks, f"{count}/7")

    console.print(table)
