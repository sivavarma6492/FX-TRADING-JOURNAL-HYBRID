"""Daily personal routines; separate keys in the existing backed-up SQLite settings table."""
import json
import sqlite3
from contextlib import closing
from datetime import date, timedelta

PREFIX = "habits.day."
DEFAULTS = (
    "Review economic news and trading sessions",
    "Define my setup and risk before trading",
    "Follow my trading plan (including no-trade days)",
    "Respect my account rules and loss limits",
    "Review my journal and reflect on decisions",
)

def parse_day(value: str) -> date:
    result = date.fromisoformat(value)
    if result.isoformat() != value:
        raise ValueError("Use YYYY-MM-DD")
    return result

def draft(day: str, previous: dict | None = None) -> dict:
    labels = [h["label"] for h in previous["items"]] if previous else DEFAULTS
    return {"day": day, "items": [{"label": label, "done": False} for label in labels], "notes": ""}

def _summary(row: dict) -> dict:
    return {"day": row["day"], "complete": sum(h["done"] for h in row["items"]), "total": len(row["items"])}

def read_tracker(path, day: str) -> dict:
    selected = parse_day(day)
    since = max(date.min, selected - timedelta(days=min(29, (selected-date.min).days))).isoformat()
    with closing(sqlite3.connect(path, timeout=10)) as con:
        records = [json.loads(v) for (v,) in con.execute(
            "SELECT value FROM app_settings WHERE key BETWEEN ? AND ? ORDER BY key",
            (PREFIX + since, PREFIX + day))]
        earlier = con.execute(
            "SELECT value FROM app_settings WHERE key >= ? AND key < ? ORDER BY key DESC LIMIT 1",
            (PREFIX + "0001-01-01", PREFIX + day)).fetchone()
        actual = next((r for r in records if r["day"] == day), None)
        # Count completed consecutive days through the selected date, no credit for unlogged days.
        streak = 0
        cursor = selected
        for key, value in con.execute(
            "SELECT key,value FROM app_settings WHERE key >= ? AND key <= ? ORDER BY key DESC",
            (PREFIX + "0001-01-01", PREFIX + day)):
            if key != PREFIX + cursor.isoformat():
                break
            summary = _summary(json.loads(value))
            if summary["total"] == 0 or summary["complete"] != summary["total"]:
                break
            streak += 1
            if cursor == date.min:
                break
            cursor -= timedelta(days=1)
    return {"entry": actual or draft(day, json.loads(earlier[0]) if earlier else None),
            "saved": actual is not None, "history": [_summary(r) for r in records], "streak": streak}

def save_tracker(path, day: str, items: list[dict], notes: str) -> dict:
    parse_day(day)
    record = {"day": day, "items": items, "notes": notes}
    # One atomic upsert per day, using the existing table. No schema revision or trade mutation.
    with closing(sqlite3.connect(path, timeout=10)) as con, con:
        con.execute("""INSERT INTO app_settings(key,value,updated_at) VALUES(?,?,CURRENT_TIMESTAMP)
          ON CONFLICT(key) DO UPDATE SET value=excluded.value,updated_at=CURRENT_TIMESTAMP""",
          (PREFIX + day, json.dumps(record, ensure_ascii=False)))
    return read_tracker(path, day)
