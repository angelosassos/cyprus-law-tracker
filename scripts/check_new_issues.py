#!/usr/bin/env python3
"""Check the Cyprus Official Gazette index (Παράρτημα Πρώτο, Μέρος Ι — general
legislation) for gazette issues newer than the last one we've processed, and
download their PDFs for the skill to read and summarize.

Prints a JSON list of {issue, date, detail_url, pdf_url, pdf_path} to stdout.
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urljoin

import requests
from requests.utils import requote_uri

INDEX_URL = (
    "https://www.mof.gov.cy/mof/gpo/gazette.nsf/dmlgaz_appsw_gr/dmlgaz_appsw_gr"
    "?OpenDocument=&OpenView=&app=16"
)
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    )
}

BASE_DIR = Path(__file__).resolve().parent.parent
STATE_FILE = BASE_DIR / "state" / "last_seen.json"
DOWNLOAD_DIR = BASE_DIR / "state" / "downloads"

ROW_RE = re.compile(
    r'href="(/mof/gpo/gazette\.nsf/All/[0-9A-F]+)\?OpenDocument">(\d+)</a></td>'
    r'<td><a href="[^"]+">(\d{2}/\d{2}/\d{4})</a>'
)
PDF_RE = re.compile(r'href="(\.\./[^"]+\$file/[^"]+\.pdf)"')


def load_last_seen():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text()).get("last_issue", 0)
    return 0


def fetch(url):
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    return resp.text


def parse_issues(html):
    issues = []
    for m in ROW_RE.finditer(html):
        detail_path, issue_no, date = m.groups()
        issues.append(
            {
                "issue": int(issue_no),
                "date": date,
                "detail_url": urljoin(INDEX_URL, detail_path + "?OpenDocument"),
            }
        )
    return issues


def find_pdf_url(detail_url):
    html = fetch(detail_url)
    m = PDF_RE.search(html)
    if not m:
        return None
    return requote_uri(urljoin(detail_url, m.group(1)))


def download_pdf(pdf_url, issue_no):
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
    dest = DOWNLOAD_DIR / f"{issue_no}.pdf"
    resp = requests.get(pdf_url, headers=HEADERS, timeout=60)
    resp.raise_for_status()
    dest.write_bytes(resp.content)
    return dest


def main():
    last_seen = load_last_seen()
    issues = parse_issues(fetch(INDEX_URL))
    new_issues = sorted(
        (i for i in issues if i["issue"] > last_seen), key=lambda i: i["issue"]
    )

    results = []
    for issue in new_issues:
        pdf_url = find_pdf_url(issue["detail_url"])
        if not pdf_url:
            print(f"WARNING: no PDF found for issue {issue['issue']}", file=sys.stderr)
            continue
        pdf_path = download_pdf(pdf_url, issue["issue"])
        results.append({**issue, "pdf_url": pdf_url, "pdf_path": str(pdf_path)})

    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
