"""Small text helpers shared by the generators."""
from __future__ import annotations

import datetime as dt
import re

from .config import MONTHS

_WORD = re.compile(r"[\wÁÉÍÓÚÑáéíóúñü$]+")


def count_words(text: str) -> int:
    return len(_WORD.findall(text))


def spoken_seconds(text: str, words_per_second: float) -> float:
    """Estimated narration length, rounded to one decimal."""
    return round(count_words(text) / words_per_second, 1)


def with_period(sentence: str) -> str:
    """Add a final period unless the sentence already ends with one (avoids 'D.C..')."""
    sentence = sentence.rstrip()
    return sentence if sentence.endswith(".") else sentence + "."


def date_range_es(start: dt.date, end: dt.date) -> str:
    if start.month == end.month:
        return f"{start.day} al {end.day} de {MONTHS[end.month - 1]}"
    return f"{start.day} de {MONTHS[start.month - 1]} al {end.day} de {MONTHS[end.month - 1]}"
