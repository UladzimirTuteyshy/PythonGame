from pathlib import Path

RECORD_FILE = Path(__file__).resolve().parent.parent / "settings.txt"


def load_record():
    try:
        return int(RECORD_FILE.read_text().strip())
    except (OSError, ValueError):
        return 0


def save_record(value):
    RECORD_FILE.write_text(str(value))
