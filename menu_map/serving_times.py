"""Works out if a part of a menu is served right now, in Newfoundland time.

This matters for lunch menus and for offers like "Monday to Wednesday".
"""

import re
from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

NEWFOUNDLAND_TIME = ZoneInfo("America/St_Johns")

DAY_NAMES = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
MINUTES_PER_HOUR = 60
MINUTES_PER_DAY = 24 * MINUTES_PER_HOUR
LAST_MINUTE_OF_DAY = MINUTES_PER_DAY - 1


@dataclass(frozen=True)
class ServingTimes:
    """Days are 0 (Monday) to 6 (Sunday), like Python's weekday(). Minutes count from midnight."""

    days: tuple[int, ...] = (0, 1, 2, 3, 4, 5, 6)
    start_minute: int = 0
    end_minute: int = LAST_MINUTE_OF_DAY

    def includes(self, moment: datetime) -> bool:
        minute_of_day = moment.hour * MINUTES_PER_HOUR + moment.minute
        is_right_time = self.start_minute <= minute_of_day <= self.end_minute
        return moment.weekday() in self.days and is_right_time

    def is_on_day_of(self, moment: datetime) -> bool:
        """True for the whole day: at 10 AM, today's lunch menu is still "today"."""
        return moment.weekday() in self.days

    @property
    def is_always(self) -> bool:
        return (
            len(self.days) == len(DAY_NAMES)
            and self.start_minute == 0
            and self.end_minute >= LAST_MINUTE_OF_DAY
        )

    def describe(self) -> str:
        """For example "Mon to Wed" or "until 3:00 PM". Empty when it is always served."""
        parts = []
        if len(self.days) == 1:
            parts.append(_short_day(self.days[0]))
        elif len(self.days) < len(DAY_NAMES):
            parts.append(f"{_short_day(self.days[0])} to {_short_day(self.days[-1])}")
        ends_early = self.end_minute < LAST_MINUTE_OF_DAY
        if self.start_minute > 0 and ends_early:
            parts.append(f"{_clock_time(self.start_minute)} to {_clock_time(self.end_minute)}")
        elif self.start_minute > 0:
            parts.append(f"from {_clock_time(self.start_minute)}")
        elif ends_early:
            parts.append(f"until {_clock_time(self.end_minute)}")
        return ", ".join(parts)


def now_in_newfoundland() -> datetime:
    return datetime.now(NEWFOUNDLAND_TIME)


def read_days_from_text(text: str) -> ServingTimes | None:
    """Understand "(MONDAY TO WEDNESDAY)". Returns None when the text names no range of days."""
    any_day = "|".join(DAY_NAMES)
    found = re.search(rf"\b({any_day})\s*(?:to|-|\u2013)\s*({any_day})\b", text, re.IGNORECASE)
    if not found:
        return None
    first_day = DAY_NAMES.index(found.group(1).lower())
    last_day = DAY_NAMES.index(found.group(2).lower())
    # The % makes "Friday to Monday" continue past the end of the week
    day_count = (last_day - first_day) % len(DAY_NAMES) + 1
    return ServingTimes(days=tuple((first_day + i) % len(DAY_NAMES) for i in range(day_count)))


def read_hours_from_text(text: str) -> ServingTimes | None:
    """Understand "11:30 am to 3:00 pm". Returns None when there are no such hours."""
    clock_time = r"(\d{1,2}):(\d{2})\s*(am|pm)"
    found = re.search(rf"{clock_time}\s*(?:to|-|\u2013)\s*{clock_time}", text, re.IGNORECASE)
    if not found:
        return None
    start_hour, start_minute, start_half, end_hour, end_minute, end_half = found.groups()
    return ServingTimes(
        start_minute=_minute_of_day(start_hour, start_minute, start_half),
        end_minute=_minute_of_day(end_hour, end_minute, end_half),
    )


def _minute_of_day(hour: str, minute: str, half_of_day: str) -> int:
    # 12 am is hour 0 and 12 pm is hour 12
    hour_24 = int(hour) % 12 + (12 if half_of_day.lower() == "pm" else 0)
    return hour_24 * MINUTES_PER_HOUR + int(minute)


def _short_day(day: int) -> str:
    return DAY_NAMES[day][:3].capitalize()


def _clock_time(minute_of_day: int) -> str:
    hour, minute = divmod(minute_of_day, MINUTES_PER_HOUR)
    half_of_day = "AM" if hour < 12 else "PM"
    return f"{hour % 12 or 12}:{minute:02d} {half_of_day}"
