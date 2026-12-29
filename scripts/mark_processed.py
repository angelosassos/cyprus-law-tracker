#!/usr/bin/env python3
"""Record the latest gazette issue number that has been fully processed and
posted, so the next daily check only picks up issues after it."""
import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
STATE_FILE = BASE_DIR / "state" / "last_seen.json"


def main():
    if len(sys.argv) != 2:
        print("Usage: mark_processed.py <issue_number>", file=sys.stderr)
        sys.exit(1)
    issue_no = int(sys.argv[1])
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps({"last_issue": issue_no}, indent=2))
    print(f"Recorded last_issue={issue_no}")


if __name__ == "__main__":
    main()
