import json
import logging
from datetime import date, datetime, timedelta
from pathlib import Path

from gradebook import grade, parse_line

data_dir = Path("data")
data_dir.mkdir(exist_ok=True)

scores_path = data_dir / "scores.txt"
scores_path.write_text("Alice:92\nBob:55\nCara:78\nDev:60\nEve:45\n")

records = [parse_line(line) for line in scores_path.read_text().splitlines() if line]

payload = {
    "generated": datetime.now().isoformat(),
    "count": len(records),
    "records": [
        {"name": record.name, "score": record.score, "grade": grade(record.score)}
        for record in records
    ],
}

results_path = data_dir / "results.json"
handle = results_path.open("w")
json.dump(payload, handle, indent=2)
handle.close()

handle = results_path.open()
parsed = json.load(handle)
handle.close()

assert parsed["count"] == len(parsed["records"])

generated = datetime.strptime(
    parsed["generated"], "%Y-%m-%dT%H:%M:%S.%f"
).strftime("%d %b %Y, %H:%M")

print(f"parsed {len(records)} records")
print(f"count: {parsed['count']}")
print(f"generated: {generated}")


# Task 2: date arithmetic + bad JSON
def days_until(deadline_iso: str) -> int:
    deadline = date.fromisoformat(deadline_iso)
    remaining = deadline - date.today()
    return remaining.days


next_month = (date.today().replace(day=1) + timedelta(days=32)).replace(day=1)
print(f"days_until({next_month.isoformat()}): {days_until(next_month.isoformat())}")

broken = '{"generated": "2026-07-29T14:05:11", "count": 5,}'
try:
    json.loads(broken)
except json.JSONDecodeError as exc:
    logging.error(f"line {exc.lineno}, column {exc.colno}, char {exc.pos}: {exc.msg}")


# Stretch: every JSON file under data/
for path in sorted(data_dir.glob("*.json")):
    try:
        document = json.loads(path.read_text())
        print(f"{path.name}: {document['generated']}")
    except (OSError, json.JSONDecodeError, KeyError) as exc:
        logging.warning(f"skipping {path.name}: {exc}")
