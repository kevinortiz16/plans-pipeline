"""Weekly publishing window for the website's `plans` table.

Rule: only the plans said in that week's video go live, they go live together, and they stay
visible for exactly `visible_days` days from the moment they are published (Sunday to Sunday).
This module only computes dates and builds SQL; it never connects to a database.
"""
from __future__ import annotations

import datetime as dt
from zoneinfo import ZoneInfo

from .config import Config


def week_bounds(any_day: dt.date) -> tuple[dt.date, dt.date]:
    """Monday..Sunday week that contains `any_day`."""
    monday = any_day - dt.timedelta(days=any_day.weekday())
    return monday, monday + dt.timedelta(days=6)


def hidden_until(week_start: dt.date) -> dt.date:
    """While a week waits to be published, `valid_until` holds that week's Sunday."""
    return week_bounds(week_start)[1]


def publish_window(now: dt.datetime, cfg: Config) -> tuple[dt.date, dt.date]:
    """(publish date, last visible date) in the configured time zone."""
    tz = ZoneInfo(cfg["publishing"]["timezone"])
    today = now.astimezone(tz).date()
    return today, today + dt.timedelta(days=cfg["publishing"]["visible_days"])


def _quote(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def publish_sql(city_slug: str, week_start: dt.date, now: dt.datetime, cfg: Config) -> str:
    """SQL that publishes exactly one city-week. Review it, then run it yourself."""
    _, until = publish_window(now, cfg)
    return (
        "update public.plans\n"
        f"   set published = true, valid_until = {_quote(until.isoformat())}\n"
        f" where city = {_quote(city_slug)}\n"
        "   and published = false\n"
        f"   and valid_until = {_quote(hidden_until(week_start).isoformat())};"
    )
