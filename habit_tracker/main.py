from __future__ import annotations

import argparse
from rich.console import Console

from habit_tracker.db import init_db, get_db_path
from habit_tracker.habits import add_habit, list_habits, mark_done, unmark_done, set_active
from habit_tracker.reports import weekly_summary

console = Console()


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="habit",
        description="Habit Tracker (SQLite + Pretty CLI)",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init", help="Create the database and tables")

    a = sub.add_parser("add", help="Add a new habit")
    a.add_argument("name", help="Habit name in quotes, e.g. \"Drink water\"")

    sub.add_parser("list", help="List habits with streaks")

    d = sub.add_parser("done", help="Mark habit done for a date (default: today)")
    d.add_argument("habit_id", type=int)
    d.add_argument("--date", default=None, help="YYYY-MM-DD")

    u = sub.add_parser("undone", help="Remove done mark for a date (default: today)")
    u.add_argument("habit_id", type=int)
    u.add_argument("--date", default=None, help="YYYY-MM-DD")

    de = sub.add_parser("deactivate", help="Deactivate a habit (keeps data)")
    de.add_argument("habit_id", type=int)

    ac = sub.add_parser("activate", help="Activate a habit")
    ac.add_argument("habit_id", type=int)

    s = sub.add_parser("summary", help="Show summaries")
    s.add_argument("period", choices=["week"])
    s.add_argument("--date", default=None, help="YYYY-MM-DD (week containing this date)")

    sub.add_parser("where", help="Show database path")

    return p


def main() -> None:
    args = build_parser().parse_args()

    try:
        if args.cmd == "init":
            init_db()
            console.print(f"✅ Database initialized at: [bold]{get_db_path()}[/]")

        elif args.cmd == "add":
            add_habit(args.name)
            console.print(f"✅ Added habit: [bold]{args.name}[/]")

        elif args.cmd == "list":
            list_habits()

        elif args.cmd == "done":
            mark_done(args.habit_id, args.date)
            console.print("✅ Marked done.")

        elif args.cmd == "undone":
            unmark_done(args.habit_id, args.date)
            console.print("✅ Removed completion.")

        elif args.cmd == "deactivate":
            set_active(args.habit_id, False)
            console.print("⏸️ Habit deactivated.")

        elif args.cmd == "activate":
            set_active(args.habit_id, True)
            console.print("✅ Habit activated.")

        elif args.cmd == "summary":
            if args.period == "week":
                weekly_summary(args.date)

        elif args.cmd == "where":
            console.print(f"DB path: [bold]{get_db_path()}[/]")

    except Exception as e:
        console.print(f"[bold red]Error:[/] {e}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
