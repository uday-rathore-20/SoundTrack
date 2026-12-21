
from collections import defaultdict


def _activity_report(history, period):
    """Group listening records by day, week or month."""
    totals = defaultdict(lambda: {
        "listening_records": 0,
        "duration_ms": 0,
    })

    for record in history or []:
        played_at = getattr(record, "played_at", None)

        if played_at is None:
            continue

        if period == "daily":
            key = played_at.strftime("%Y-%m-%d")

        elif period == "weekly":
            year, week, _ = played_at.isocalendar()
            key = f"{year}-W{week:02d}"

        elif period == "monthly":
            key = played_at.strftime("%Y-%m")

        else:
            raise ValueError(
                "Period must be daily, weekly or monthly."
            )

        totals[key]["listening_records"] += 1
        totals[key]["duration_ms"] += (
            getattr(record, "duration_ms", 0) or 0
        )

    return [
        {
            "period": key,
            "listening_records": value["listening_records"],
            "duration_ms": value["duration_ms"],
            "duration_minutes": round(
                value["duration_ms"] / 60000, 2
            ),
        }
        for key, value in sorted(totals.items())
    ]


def get_daily_activity(history):
    return _activity_report(history, "daily")


def get_weekly_activity(history):
    return _activity_report(history, "weekly")


def get_monthly_activity(history):
    return _activity_report(history, "monthly")
