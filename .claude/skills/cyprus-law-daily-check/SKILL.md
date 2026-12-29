---
name: cyprus-law-daily-check
description: Daily check for newly enacted Cyprus laws (Official Gazette, Παράρτημα Πρώτο Μέρος Ι), summarize each in plain Greek, and post the summary to the Cyprus Law Tracker Facebook Page. Run once per day via schedule.
---

# Cyprus Law Daily Check

Checks the Cyprus Official Gazette for gazette issues published since the
last run, extracts each individual law from the issue PDF(s), writes a
plain-language Greek summary of each, and posts it to the Facebook Page.
Text only for now — no images.

## Steps

1. From the repo root, make sure dependencies are available:
   ```
   python3 -m venv venv 2>/dev/null; ./venv/bin/pip install -q -r requirements.txt
   ```

2. Pull the latest state (in case a previous run updated it from a
   different environment):
   ```
   git pull --rebase
   ```

3. Run the checker:
   ```
   ./venv/bin/python scripts/check_new_issues.py
   ```
   This prints a JSON list of newly published gazette issues (empty list
   `[]` if there's nothing new). Each entry has `issue`, `date`, and
   `pdf_path` (the downloaded PDF, under `state/downloads/`).

4. **If the list is empty**, stop here — report "no new laws today" and
   do not touch git or Facebook.

5. **For each issue**, in ascending issue-number order:
   a. Read the PDF at `pdf_path` (use the Read tool — it extracts text
      directly). A single issue can contain more than one law. Identify
      each distinct law by its heading, e.g. `Ν. 191(Ι)/2026` followed by
      `ΝΟΜΟΣ ΠΟΥ ...`.
   b. For each law found, write a short Greek-language summary aimed at a
      general audience (not legal text): 2-4 sentences, plain Greek,
      covering what the law changes and who it affects. Start the post
      with the law's citation, e.g. "Ν. 191(Ι)/2026 — <one-line topic>".
      Do not translate to English. Do not invent content not in the PDF —
      if a law's substance is unclear from the extracted text, say so
      briefly rather than guessing.
   c. Post each law's summary as its own Facebook post:
      ```
      ./venv/bin/python scripts/post_to_facebook.py --text "<summary>" --live
      ```
      (Omit `--live` to dry-run instead — it will still print what would be
      posted. If `FB_PAGE_ID`/`FB_PAGE_ACCESS_TOKEN` aren't set in `.env`,
      `--live` automatically falls back to dry-run and says so.)
   d. Only after every law in this issue has posted successfully, mark it
      processed:
      ```
      ./venv/bin/python scripts/mark_processed.py <issue_number>
      ```

6. If any issue was marked processed (state changed), commit and push the
   updated state so future runs — even from a fresh clone — pick up where
   this one left off:
   ```
   git add state/last_seen.json
   git commit -m "Mark gazette issue(s) through <highest issue number> as processed"
   git push
   ```

7. Report a short summary: which issues/laws were found, what was posted
   (or would have been posted, if still in dry-run), and the new
   last-processed issue number.

## Notes

- `state/downloads/*.pdf` is gitignored — it's scratch space for this run,
  not meant to be committed.
- If `check_new_issues.py` raises a connection error from the gazette
  site, report the failure plainly rather than silently skipping the day
  — don't advance `last_seen.json` on a failed check.
