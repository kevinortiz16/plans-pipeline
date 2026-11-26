import datetime as dt

from plans_pipeline.text import count_words, date_range_es, spoken_seconds, with_period


def test_count_words_handles_spanish_accents_and_prices():
    assert count_words("Mañana: café y $15, ¡increíble!") == 5


def test_spoken_seconds_uses_words_per_second():
    assert spoken_seconds(" ".join(["palabra"] * 27), 2.7) == 10.0


def test_with_period_never_doubles_the_period():
    assert with_period("en Washington D.C.") == "en Washington D.C."
    assert with_period("en Miami") == "en Miami."


def test_date_range_same_and_cross_month():
    assert date_range_es(dt.date(2026, 12, 7), dt.date(2026, 12, 13)) == "7 al 13 de diciembre"
    assert date_range_es(dt.date(2026, 11, 30), dt.date(2026, 12, 6)) == "30 de noviembre al 6 de diciembre"
