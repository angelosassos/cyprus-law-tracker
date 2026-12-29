---
name: cyprus-law-daily-check
description: Daily check for newly enacted Cyprus laws (Official Gazette, Παράρτημα Πρώτο Μέρος Ι), summarize each in plain Greek, generate a summary image, and post it to the Cyprus Law Tracker Facebook Page. Run once per day via schedule.
---

# Cyprus Law Daily Check

Checks the Cyprus Official Gazette for gazette issues published since the
last run, extracts each individual law from the issue PDF(s), writes a
plain-language Greek summary, generates a summary image, and posts it
(image + caption) to the Facebook Page.

**Per-party vote breakdowns are not part of the automated flow.**
Nomoplatform.cy (the best structured source for that) currently blocks all
automated access with a Cloudflare human-verification challenge — see
project notes. Full per-party breakdowns only get added later, by hand,
once/if Oxygono (the NGO behind Nomoplatform) grants access, or when a
user manually supplies the data for a specific law. Don't attempt to
scrape or bypass that site from this skill.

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
   b. For each law found:
      - Write a short Greek-language **title** (the law's name) and a
        2-4 sentence plain-Greek **description** of what it changes and
        who it affects. Do not invent content not in the PDF — if a
        law's substance is unclear from the extracted text, say so
        briefly rather than guessing.
      - **Optionally**, do a *single* targeted web search for this law's
        aggregate plenary vote tally (e.g. `"<law citation>" ψήφους υπέρ
        κατά`). If a credible source gives a clear for/against count,
        use it. If nothing turns up quickly, don't keep searching —
        move on without a vote section. Never fabricate a count, and
        never attempt a per-party breakdown here (see note above).
      - Generate the summary image:
        ```
        ./venv/bin/python scripts/generate_image.py \
          --law-number "<e.g. Ν. 191(Ι)/2026>" \
          --title "<law name>" \
          --description "<plain-Greek description>" \
          [--votes-for <N> --votes-against <N>] \
          --out state/downloads/<issue>_<law-slug>.png
        ```
        Omit `--votes-for`/`--votes-against` entirely when no tally was
        found — the image adapts automatically (shorter card, no vote
        section). Never pass `--for-parties`/`--against-parties`/
        `--notvoted-note` from this automated flow; those are for
        manually-supplied data only.
      - Post the image with a short caption (the title + one line of the
        description works well as the caption; the image itself carries
        the detail):
        ```
        ./venv/bin/python scripts/post_to_facebook.py \
          --text "<short caption>" --image "<path from above>" --live
        ```
        (Omit `--live` to dry-run instead — it will still print what
        would be posted. If `FB_PAGE_ID`/`FB_PAGE_ACCESS_TOKEN` aren't
        set in `.env`, `--live` automatically falls back to dry-run and
        says so.)
   c. Only after every law in this issue has posted successfully, mark it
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
   (or would have been posted, if still in dry-run) and whether each
   included a vote tally, and the new last-processed issue number.

## Notes

- `state/downloads/*` is gitignored — it's scratch space for this run
  (PDFs and generated images), not meant to be committed.
- If `check_new_issues.py` raises a connection error from the gazette
  site, report the failure plainly rather than silently skipping the day
  — don't advance `last_seen.json` on a failed check.
- Never add real party logos to the automated image unless the user has
  manually supplied confirmed per-party data for that specific law (see
  `scripts/generate_image.py`'s `--for-parties`/`--against-parties`).
