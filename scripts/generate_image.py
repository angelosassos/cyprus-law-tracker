#!/usr/bin/env python3
"""Generate a text-only summary image for a law, for posting alongside (or
instead of) the Facebook text post. Deliberately avoids any official party
or parliament logos/seals (trademark + impersonation risk) — uses plain
text and neutral colors only. Vote-breakdown fields are optional, since we
have no reliable automated source for them (see SKILL.md)."""
import argparse
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1080, 1080
BG = (247, 246, 242)
INK = (30, 30, 30)
MUTED = (120, 120, 120)
FOR_COLOR = (60, 140, 90)
AGAINST_COLOR = (180, 70, 70)

FONT_DIR = Path("/System/Library/Fonts/Supplemental")
REGULAR = FONT_DIR / "Arial.ttf"
BOLD = FONT_DIR / "Arial Bold.ttf"


def font(path, size):
    return ImageFont.truetype(str(path), size)


def wrap_draw(draw, text, xy, f, max_width, fill, line_spacing=1.3):
    x, y = xy
    avg_char_w = draw.textlength("Νομοθεσία", font=f) / len("Νομοθεσία")
    wrap_width = max(10, int(max_width / avg_char_w))
    lines = textwrap.wrap(text, width=wrap_width)
    line_height = f.size * line_spacing
    for line in lines:
        draw.text((x, y), line, font=f, fill=fill)
        y += line_height
    return y


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--law-number", required=True, help='e.g. "Ν. 191(Ι)/2026"')
    parser.add_argument("--title", required=True, help="Law title in Greek")
    parser.add_argument("--gazette-date", required=True, help="e.g. 23/12/2026")
    parser.add_argument("--gazette-issue", required=True, help="e.g. 5109")
    parser.add_argument("--votes-for", type=int, default=None)
    parser.add_argument("--votes-against", type=int, default=None)
    parser.add_argument("--opposition-note", default=None, help="Who voted against, in Greek")
    parser.add_argument("--source-note", default=None, help="Where vote data came from")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    img = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(img)

    f_label = font(BOLD, 28)
    f_lawno = font(BOLD, 64)
    f_title = font(REGULAR, 40)
    f_meta = font(REGULAR, 28)
    f_vote_header = font(BOLD, 32)
    f_vote_num = font(BOLD, 56)
    f_vote_label = font(REGULAR, 26)
    f_footer = font(REGULAR, 22)

    margin = 70
    y = 60

    draw.text((margin, y), "ΑΝΕΞΑΡΤΗΤΗ ΠΑΡΑΚΟΛΟΥΘΗΣΗ ΝΟΜΟΘΕΣΙΑΣ", font=f_label, fill=MUTED)
    y += 50
    draw.line([(margin, y), (WIDTH - margin, y)], fill=(210, 208, 200), width=2)
    y += 40

    draw.text((margin, y), args.law_number, font=f_lawno, fill=INK)
    y += 90

    y = wrap_draw(draw, args.title, (margin, y), f_title, WIDTH - 2 * margin, INK)
    y += 30

    draw.text(
        (margin, y),
        f"Δημοσιεύτηκε: {args.gazette_date}  ·  Επίσημη Εφημερίδα, Αρ. {args.gazette_issue}",
        font=f_meta, fill=MUTED,
    )
    y += 70

    if args.votes_for is not None and args.votes_against is not None:
        draw.line([(margin, y), (WIDTH - margin, y)], fill=(210, 208, 200), width=2)
        y += 40
        draw.text((margin, y), "ΑΠΟΤΕΛΕΣΜΑ ΨΗΦΟΦΟΡΙΑΣ", font=f_vote_header, fill=INK)
        y += 55

        total = args.votes_for + args.votes_against
        bar_width = WIDTH - 2 * margin
        for_width = int(bar_width * args.votes_for / total) if total else 0
        bar_y = y
        bar_h = 44
        draw.rectangle([margin, bar_y, margin + bar_width, bar_y + bar_h], fill=(225, 223, 216))
        draw.rectangle([margin, bar_y, margin + for_width, bar_y + bar_h], fill=FOR_COLOR)
        y += bar_h + 20

        draw.text((margin, y), f"{args.votes_for} ΥΠΕΡ", font=f_vote_num, fill=FOR_COLOR)
        against_text = f"{args.votes_against} ΚΑΤΑ"
        against_w = draw.textlength(against_text, font=f_vote_num)
        draw.text((WIDTH - margin - against_w, y), against_text, font=f_vote_num, fill=AGAINST_COLOR)
        y += 80

        if args.opposition_note:
            y = wrap_draw(
                draw, f"Κατά ψήφισαν: {args.opposition_note}",
                (margin, y), f_vote_label, WIDTH - 2 * margin, MUTED,
            )
            y += 20

    footer_y = HEIGHT - 90
    draw.line([(margin, footer_y - 20), (WIDTH - margin, footer_y - 20)], fill=(210, 208, 200), width=2)
    source_line = "Πηγή: Επίσημη Εφημερίδα Κυπριακής Δημοκρατίας"
    if args.source_note:
        source_line += f"  ·  {args.source_note}"
    draw.text((margin, footer_y), source_line, font=f_footer, fill=MUTED)
    draw.text(
        (margin, footer_y + 28),
        "Ανεξάρτητη σελίδα παρακολούθησης — χωρίς σχέση με τη Βουλή ή κόμματα",
        font=f_footer, fill=MUTED,
    )

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    img.save(args.out)
    print(f"Saved: {args.out}")


if __name__ == "__main__":
    main()
