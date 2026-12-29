#!/usr/bin/env python3
"""Post a text update (optionally with an image) to the Cyprus Law Tracker
Facebook Page via the Graph API.

Defaults to dry-run (prints the post instead of publishing). Pass --live to
actually publish; this still requires FB_PAGE_ID and FB_PAGE_ACCESS_TOKEN to
be set (in the environment or a .env file).
"""
import argparse
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

GRAPH_VERSION = "v21.0"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", required=True, help="Post text / caption (Greek summary)")
    parser.add_argument("--image", default=None, help="Path to an image to post alongside the text")
    parser.add_argument(
        "--live", action="store_true", help="Actually publish (default: dry-run)"
    )
    args = parser.parse_args()

    page_id = os.environ.get("FB_PAGE_ID")
    token = os.environ.get("FB_PAGE_ACCESS_TOKEN")

    if args.image and not Path(args.image).exists():
        print(f"ERROR: image not found: {args.image}", file=sys.stderr)
        sys.exit(1)

    if not args.live or not page_id or not token:
        print("[DRY RUN] Would post to Facebook Page:")
        if args.image:
            print(f"(with image: {args.image})")
        print(args.text)
        if args.live and (not page_id or not token):
            print(
                "\nMissing FB_PAGE_ID or FB_PAGE_ACCESS_TOKEN — set them in .env to "
                "actually publish.",
                file=sys.stderr,
            )
        return

    if args.image:
        with open(args.image, "rb") as f:
            resp = requests.post(
                f"https://graph.facebook.com/{GRAPH_VERSION}/{page_id}/photos",
                data={"caption": args.text, "access_token": token},
                files={"source": f},
                timeout=60,
            )
    else:
        resp = requests.post(
            f"https://graph.facebook.com/{GRAPH_VERSION}/{page_id}/feed",
            data={"message": args.text, "access_token": token},
            timeout=30,
        )
    if resp.status_code != 200:
        print(f"ERROR posting to Facebook: {resp.status_code} {resp.text}", file=sys.stderr)
        sys.exit(1)
    result = resp.json()
    post_id = result.get("post_id") or result.get("id")
    print(f"Posted: https://www.facebook.com/{post_id}")


if __name__ == "__main__":
    main()
