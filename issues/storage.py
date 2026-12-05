import json
from pathlib import Path

from django.conf import settings


REPORTERS_FILE = Path(settings.BASE_DIR) / "reporters.json"
ISSUES_FILE = Path(settings.BASE_DIR) / "issues.json"


def read_records(path):
    with path.open(encoding="utf-8") as data_file:
        records = json.load(data_file)
    if not isinstance(records, list):
        raise ValueError(f"{path.name} must contain a JSON list")
    return records


def write_records(path, records):
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    with temporary_path.open("w", encoding="utf-8") as data_file:
        json.dump(records, data_file, indent=2)
        data_file.write("\n")
    temporary_path.replace(path)


def next_id(records):
    return max((record["id"] for record in records), default=0) + 1
