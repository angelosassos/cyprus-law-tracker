#!/usr/bin/env python3
"""Post a text update to the Cyprus Law Tracker Facebook Page via the Graph API.

Defaults to dry-run (prints the post instead of publishing). Pass --live to
actually publish; this still requires FB_PAGE_ID and FB_PAGE_ACCESS_TOKEN to
be set (in the environment or a .env file).
"""
import argparse
import os
import sys

import requests
from dotenv import load_dotenv

load_dotenv()

GRAPH_VERSION = "v21.0"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", required=True, help="Post text (Greek summary)")
    parser.add_argument(
        "--live", action="store_true", help="Actually publish (default: dry-run)"
    )
    args = parser.parse_args()

    page_id = os.environ.get("FB_PAGE_ID")
    token = os.environ.get("FB_PAGE_ACCESS_TOKEN")

    if not args.live or not page_id or not token:
        print("[DRY RUN] Would post to Facebook Page:")
        print(args.text)
        if args.live and (not page_id or not token):
            print(
                "\nMissing FB_PAGE_ID or FB_PAGE_ACCESS_TOKEN — set them in .env to "
                "actually publish.",
                file=sys.stderr,
            )
        return

    resp = requests.post(
        f"https://graph.facebook.com/{GRAPH_VERSION}/{page_id}/feed",
        data={"message": args.text, "access_token": token},
        timeout=30,
    )
    if resp.status_code != 200:
        print(f"ERROR posting to Facebook: {resp.status_code} {resp.text}", file=sys.stderr)
        sys.exit(1)
    result = resp.json()
    print(f"Posted: https://www.facebook.com/{result.get('id')}")


if __name__ == "__main__":
    main()
