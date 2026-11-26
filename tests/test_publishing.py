import datetime as dt

from plans_pipeline import publishing

NY = dt.timezone(dt.timedelta(hours=-5))


def test_week_runs_monday_to_sunday():
    assert publishing.week_bounds(dt.date(2026, 12, 9)) == (dt.date(2026, 12, 7), dt.date(2026, 12, 13))
    assert publishing.week_bounds(dt.date(2026, 12, 13)) == (dt.date(2026, 12, 7), dt.date(2026, 12, 13))


def test_publishing_on_sunday_lasts_until_next_sunday(cfg):
    published, until = publishing.publish_window(dt.datetime(2026, 12, 6, 18, 0, tzinfo=NY), cfg)
    assert (published, until) == (dt.date(2026, 12, 6), dt.date(2026, 12, 13))


def test_window_uses_new_york_date_not_utc(cfg):
    # 11 pm in New York is already the next day in UTC; the window must start on the local date.
    late_night_utc = dt.datetime(2026, 12, 7, 4, 0, tzinfo=dt.timezone.utc)
    assert publishing.publish_window(late_night_utc, cfg)[0] == dt.date(2026, 12, 6)


def test_sql_targets_one_city_and_one_hidden_week(cfg):
    sql = publishing.publish_sql("washington-dc", dt.date(2026, 12, 9), dt.datetime(2026, 12, 6, 18, tzinfo=NY), cfg)
    assert "where city = 'washington-dc'" in sql
    assert "and published = false" in sql
    assert "valid_until = '2026-12-13';" in sql
    assert "delete" not in sql.lower()


def test_sql_escapes_quotes(cfg):
    sql = publishing.publish_sql("o'hare", dt.date(2026, 12, 9), dt.datetime(2026, 12, 6, tzinfo=NY), cfg)
    assert "'o''hare'" in sql
