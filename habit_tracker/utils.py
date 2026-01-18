from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Iterable


def parse_iso_date(s: str) -> date:
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError as e:
        raise ValueError("Invalid date format. Use YYYY-MM-DD.") from e


def iso(d: date) -> str:
    return d.strftime("%Y-%m-%d")


def today() -> date:
    return date.today()


def week_bounds(containing: date) -> tuple[date, date]:
    """Returns Monday..Sunday for the week containing `containing`."""
    monday = containing - timedelta(days=containing.weekday())
    sunday = monday + timedelta(days=6)
    return monday, sunday


def daterange(start: date, end: date) -> Iterable[date]:
    """Inclusive range start..end."""
    cur = start
    while cur <= end:
        yield cur
        cur += timedelta(days=1)


@dataclass(frozen=True)
class WeekView:
    start: date
    end: date

    @property
    def days(self) -> list[date]:
        return list(daterange(self.start, self.end))

    @property
    def labels(self) -> list[str]:
        # Mon..Sun short labels
        return ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
