"""Read the next calendar check from the installed daily/hourly schedule."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone, tzinfo
from pathlib import Path
import plistlib
import stat
from zoneinfo import ZoneInfo

from app.family_calendar_delivery_readiness import (
    DEFAULT_FAMILY_CALENDAR_PLANNER_PATH,
    DEFAULT_FAMILY_CALENDAR_PLANNER_RUNNER_PATH,
    MAX_PLANNER_BYTES,
    _planner_document_matches,
)


def inspect_family_calendar_next_check(
    *,
    now: datetime | None = None,
    planner_path: Path = DEFAULT_FAMILY_CALENDAR_PLANNER_PATH,
    planner_runner_path: Path = DEFAULT_FAMILY_CALENDAR_PLANNER_RUNNER_PATH,
    local_timezone: tzinfo | None = None,
) -> dict[str, object]:
    """Predict a calendar interval, never a delivery or a RunAtLoad invocation.

    launchd calendar intervals follow the Mac's timezone. Read its transition
    rules rather than retaining today's fixed UTC offset across midnight/DST.
    Callers separately establish that the planner and configuration are ready.
    """
    unavailable = {
        "status": "unavailable",
        "next_check_at": None,
        "message": "Čas další kontroly e-mailů se nepodařilo ověřit.",
        "read_only": True,
    }
    try:
        if local_timezone is None:
            with Path("/etc/localtime").open("rb") as source:
                local_timezone = ZoneInfo.from_file(source)
        current = now or datetime.now(timezone.utc)
        if current.tzinfo is None or current.utcoffset() is None:
            return unavailable
        current = current.astimezone(local_timezone)
        path = Path(planner_path)
        if path.is_symlink():
            return unavailable
        info = path.stat()
        if (not stat.S_ISREG(info.st_mode) or info.st_size > MAX_PLANNER_BYTES
                or stat.S_IMODE(info.st_mode) & 0o022):
            return unavailable
        with path.open("rb") as source:
            payload = source.read(MAX_PLANNER_BYTES + 1)
        if len(payload) > MAX_PLANNER_BYTES:
            return unavailable
        document = plistlib.loads(payload)
        if not _planner_document_matches(document, Path(planner_runner_path)):
            return unavailable
        interval = document["StartCalendarInterval"]
        intervals = interval if isinstance(interval, list) else [interval]
        # Never silently interpret an additional weekday/day/month as daily.
        if not intervals or any(
            set(item) != {"Hour", "Minute"}
            or type(item["Hour"]) is not int or not 0 <= item["Hour"] <= 23
            or type(item["Minute"]) is not int or not 0 <= item["Minute"] <= 59
            for item in intervals
        ):
            return unavailable
        candidates = []
        for day_offset in range(3):
            day = current.date() + timedelta(days=day_offset)
            for item in intervals:
                for fold in (0, 1):
                    candidate = datetime(
                        day.year, day.month, day.day, item["Hour"], item["Minute"],
                        tzinfo=local_timezone, fold=fold,
                    )
                    instant = candidate.astimezone(timezone.utc)
                    # A nonexistent DST wall time has no exact round trip.
                    if (instant > current.astimezone(timezone.utc)
                            and instant.astimezone(local_timezone) == candidate):
                        candidates.append(candidate)
        if not candidates:
            return unavailable
        following = min(candidates, key=lambda value: value.astimezone(timezone.utc))
        days = (following.date() - current.date()).days
        day_label = ("dnes" if days == 0 else "zítra" if days == 1 else
                     f"{following.day}. {following.month}. {following.year}")
        return {
            "status": "scheduled",
            "next_check_at": following.isoformat(),
            "message": (
                f"Další plánovaná kontrola e-mailů: {day_label} v {following:%H:%M} "
                "(čas Macu). Odeslání závisí na splatných upozorněních "
                "a výsledku předchozích pokusů."
            ),
            "read_only": True,
        }
    except Exception:  # Filesystem/plist errors must not expose private paths.
        return unavailable
