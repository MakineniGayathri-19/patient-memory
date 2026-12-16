"""Checks what the AI remembered against the original hospital records.

An AI can get a date slightly wrong or describe something that is not in the file.
Every remembered event is traced to the record it came from. A wrong date is fixed
when the record is clear, and anything that cannot be traced is marked.
"""
import re
from datetime import date, datetime

MONTHS = ("January|February|March|April|May|June|July|August|September|October|"
          "November|December")
WRITTEN_DATE = re.compile(rf"(?:(\d{{1,2}}) to )?(\d{{1,2}}) ({MONTHS}) (\d{{4}})")
ISO_DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
COMMON_WORDS = {"with", "from", "that", "this", "after", "units", "mg/dl", "blood",
                "without", "recorded", "treated", "treatment", "reported", "level"}


def key_words(texts):
    """Words long enough to mean something, such as "glargine" or "ulcer"."""
    return {word.strip(".") for text in texts
            for word in re.findall(r"[a-z0-9./]+", text.lower())
            if len(word.strip(".")) > 3} - COMMON_WORDS


def dates_in(record):
    """Every date a record speaks about, including the day it was written."""
    found = {record["date"], *ISO_DATE.findall(record["text"])}
    for first, last, month, year in WRITTEN_DATE.findall(record["text"]):
        for day in filter(None, (first, last)):
            try:
                found.add(datetime.strptime(f"{day} {month} {year}", "%d %B %Y")
                          .date().isoformat())
            except ValueError:
                pass  # for example "31 June"
    return found


def is_date(text):
    try:
        date.fromisoformat(text)
        return True
    except ValueError:
        return False


def ground(event, records):
    """Add record_id to an event, and repair its date if the record settles it."""
    about = key_words([event["what_happened"], event["effect"]])
    matches = []
    for record in records:
        if record["kind"] == "doctor's correction":
            continue  # it quotes the wrong event, so it cannot support one
        shared = len(about & key_words([record["text"]]))
        if shared:
            matches.append((event["date"] in dates_in(record), shared, record))
    if not matches:
        return {**event, "record_id": None, "date_confirmed": False}

    confirmed, _, record = max(matches, key=lambda match: match[:2])
    if confirmed:
        return {**event, "record_id": record["id"], "date_confirmed": True}
    # No matching record has this date. If the best one has a single date, that is
    # the right one. With several, choosing would be a guess, so only mark it.
    dates = dates_in(record)
    if len(dates) == 1:
        return {**event, "record_id": record["id"], "date": dates.pop(),
                "date_confirmed": True}
    return {**event, "record_id": record["id"], "date_confirmed": False}
