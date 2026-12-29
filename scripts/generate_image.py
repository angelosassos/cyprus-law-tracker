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

WIDTH, HEIGHT = 1080, 1350
BG = (247, 246, 242)
INK = (30, 30, 30)
MUTED = (120, 120, 120)
FOR_COLOR = (60, 140, 90)
AGAINST_COLOR = (180, 70, 70)
ABSTAIN_COLOR = (170, 168, 160)

FONT_DIR = Path("/System/Library/Fonts/Supplemental")
REGULAR = FONT_DIR / "Arial.ttf"
BOLD = FONT_DIR / "Arial Bold.ttf"

DEFAULT_TOTAL_SEATS = 56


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
    parser.add_argument("--title", required=True, help="Name of the law, in Greek")
    parser.add_argument("--description", required=True, help="Plain-language description of what the law does")
    parser.add_argument("--vote-date", default="(δεν έχει επιβεβαιωθεί)", help="Date voted in plenary")
    parser.add_argument("--proposer", default="(δεν έχει επιβεβαιωθεί)", help="Who proposed the bill")
    parser.add_argument("--total-seats", type=int, default=DEFAULT_TOTAL_SEATS)
    parser.add_argument("--votes-for", type=int, required=True)
    parser.add_argument("--votes-against", type=int, required=True)
    parser.add_argument("--opposition-note", default=None, help="Who voted against, in Greek")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    img = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(img)

    f_label = font(BOLD, 26)
    f_tag = font(BOLD, 30)
    f_title = font(BOLD, 46)
    f_desc = font(REGULAR, 32)
    f_meta = font(REGULAR, 26)
    f_vote_header = font(BOLD, 30)
    f_vote_num = font(BOLD, 40)
    f_vote_label = font(REGULAR, 24)
    f_footer = font(REGULAR, 22)

    margin = 70
    y = 55

    draw.text((margin, y), "ΑΝΕΞΑΡΤΗΤΗ ΠΑΡΑΚΟΛΟΥΘΗΣΗ ΝΟΜΟΘΕΣΙΑΣ", font=f_label, fill=MUTED)
    y += 46
    draw.line([(margin, y), (WIDTH - margin, y)], fill=(210, 208, 200), width=2)
    y += 36

    # Title: law number tag + name
    draw.text((margin, y), args.law_number, font=f_tag, fill=MUTED)
    y += 46
    y = wrap_draw(draw, args.title, (margin, y), f_title, WIDTH - 2 * margin, INK, line_spacing=1.25)
    y += 30

    # Description
    y = wrap_draw(draw, args.description, (margin, y), f_desc, WIDTH - 2 * margin, INK, line_spacing=1.35)
    y += 30

    # Meta: vote date + proposer
    draw.text((margin, y), f"Ψηφίστηκε: {args.vote_date}", font=f_meta, fill=MUTED)
    y += 36
    y = wrap_draw(draw, f"Πρόταση: {args.proposer}", (margin, y), f_meta, WIDTH - 2 * margin, MUTED)
    y += 40

    draw.line([(margin, y), (WIDTH - margin, y)], fill=(210, 208, 200), width=2)
    y += 36
    draw.text((margin, y), "ΑΠΟΤΕΛΕΣΜΑ ΨΗΦΟΦΟΡΙΑΣ", font=f_vote_header, fill=INK)
    y += 50

    total_seats = args.total_seats
    did_not_vote = max(0, total_seats - args.votes_for - args.votes_against)
    bar_width = WIDTH - 2 * margin
    bar_y = y
    bar_h = 50

    for_w = int(bar_width * args.votes_for / total_seats)
    against_w = int(bar_width * args.votes_against / total_seats)
    abstain_w = bar_width - for_w - against_w

    x0 = margin
    draw.rectangle([x0, bar_y, x0 + for_w, bar_y + bar_h], fill=FOR_COLOR)
    x0 += for_w
    draw.rectangle([x0, bar_y, x0 + against_w, bar_y + bar_h], fill=AGAINST_COLOR)
    x0 += against_w
    draw.rectangle([x0, bar_y, x0 + abstain_w, bar_y + bar_h], fill=ABSTAIN_COLOR)

    # Majority cutoff line (simple majority of total seats)
    cutoff_fraction = (total_seats / 2) / total_seats
    cutoff_x = margin + int(bar_width * cutoff_fraction)
    draw.line([(cutoff_x, bar_y - 14), (cutoff_x, bar_y + bar_h + 14)], fill=(20, 20, 20), width=5)

    y = bar_y + bar_h + 34
    draw.text((margin, y), f"ΑΠΑΙΤΟΥΜΕΝΗ ΠΛΕΙΟΨΗΦΙΑ: {total_seats // 2 + 1} / {total_seats} ΕΔΡΕΣ",
              font=f_vote_label, fill=MUTED)
    y += 46

    # Three columns of numbers
    col_w = bar_width / 3
    cols = [
        (f"{args.votes_for}", "ΥΠΕΡ", FOR_COLOR),
        (f"{args.votes_against}", "ΚΑΤΑ", AGAINST_COLOR),
        (f"{did_not_vote}", "ΔΕΝ ΨΗΦΙΣΑΝ", ABSTAIN_COLOR),
    ]
    for i, (num, label, color) in enumerate(cols):
        cx = margin + int(col_w * i)
        draw.text((cx, y), num, font=f_vote_num, fill=color)
        draw.text((cx, y + 52), label, font=f_vote_label, fill=MUTED)
    y += 110

    if args.opposition_note:
        y = wrap_draw(
            draw, f"Κατά ψήφισαν: {args.opposition_note}",
            (margin, y), f_vote_label, WIDTH - 2 * margin, MUTED,
        )

    footer_y = HEIGHT - 60
    draw.line([(margin, footer_y - 20), (WIDTH - margin, footer_y - 20)], fill=(210, 208, 200), width=2)
    draw.text(
        (margin, footer_y),
        "Ανεξάρτητη σελίδα παρακολούθησης — χωρίς σχέση με τη Βουλή ή κόμματα",
        font=f_footer, fill=MUTED,
    )

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    img.save(args.out)
    print(f"Saved: {args.out}")


if __name__ == "__main__":
    main()
