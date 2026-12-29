#!/usr/bin/env python3
"""Generate a summary image for a law, for posting alongside (or instead
of) the Facebook text post. The per-party breakdown section uses real
party logos (trademarked — reused here with that risk knowingly accepted,
see project notes) when a party's vote is confirmed from a source; use
the free-text "note" fields for anything not confirmed rather than
guessing which party goes where."""
import argparse
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH = 1080
SCRATCH_HEIGHT_WITH_VOTES = 2600  # generous; cropped to actual content afterward
HEIGHT_NO_VOTES = 660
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


def parse_party_list(spec):
    """Parse 'Name:logo_path:seats,Name2:logo_path2:seats2' into
    [(name, logo_path, seats_or_None), ...]. Seats field is optional."""
    if not spec:
        return []
    entries = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        fields = part.split(":")
        name = fields[0].strip()
        path = fields[1].strip() if len(fields) > 1 and fields[1].strip() else None
        seats = fields[2].strip() if len(fields) > 2 and fields[2].strip() else None
        entries.append((name, path, seats))
    return entries


def draw_party_column(img, draw, x, y, col_w, header, color, parties, note, f_header, f_name, f_note):
    x, y = int(x), int(y)
    draw.text((x, y), header, font=f_header, fill=color)
    y += 44
    logo_size = 72
    for name, logo_path, seats in parties:
        label = f"{name} ({seats})" if seats else name
        if logo_path and Path(logo_path).exists():
            logo = Image.open(logo_path).convert("RGBA")
            logo.thumbnail((logo_size, logo_size))
            img.paste(logo, (x, y), logo)
            draw.text((x + logo_size + 14, y + logo_size // 2 - 14), label, font=f_name, fill=INK)
            y += logo_size + 16
        else:
            draw.text((x, y), label, font=f_name, fill=INK)
            y += f_name.size + 14
    if note:
        y += 6
        y = wrap_draw(draw, note, (x, y), f_note, col_w - 10, MUTED, line_spacing=1.3)
    return y


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--law-number", required=True, help='e.g. "Ν. 191(Ι)/2026"')
    parser.add_argument("--title", required=True, help="Name of the law, in Greek")
    parser.add_argument("--description", required=True, help="Plain-language description of what the law does")
    parser.add_argument("--vote-date", default=None, help="Date voted in plenary (omit line if not provided)")
    parser.add_argument("--proposer", default=None, help="Who proposed the bill (omit line if not provided)")
    parser.add_argument("--total-seats", type=int, default=DEFAULT_TOTAL_SEATS)
    parser.add_argument("--votes-for", type=int, default=None, help="Omit entire vote section if not known")
    parser.add_argument("--votes-against", type=int, default=None)
    parser.add_argument("--for-parties", default=None, help="Comma list 'Name:logo_path' confirmed voting for")
    parser.add_argument("--for-note", default=None, help="Free text for the ΥΠΕΡ column, e.g. unconfirmed remainder")
    parser.add_argument("--against-parties", default=None, help="Comma list 'Name:logo_path' confirmed voting against")
    parser.add_argument("--against-note", default=None, help="Free text for the ΚΑΤΑ column")
    parser.add_argument("--notvoted-parties", default=None, help="Comma list 'Name:logo_path:seats' confirmed not voting/abstaining")
    parser.add_argument("--notvoted-note", default=None, help="Free text for the third column")
    parser.add_argument("--col3-label", default="ΔΕΝ ΨΗΦΙΣΑΝ", help="Header for the third column (e.g. ΑΠΟΧΗ, ΑΠΩΝ, or a combination — match what the source actually says)")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    has_votes = args.votes_for is not None and args.votes_against is not None
    HEIGHT = SCRATCH_HEIGHT_WITH_VOTES if has_votes else HEIGHT_NO_VOTES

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

    # Meta: vote date + proposer (only drawn when actually known)
    if args.vote_date:
        draw.text((margin, y), f"Ψηφίστηκε: {args.vote_date}", font=f_meta, fill=MUTED)
        y += 36
    if args.proposer:
        y = wrap_draw(draw, f"Πρόταση: {args.proposer}", (margin, y), f_meta, WIDTH - 2 * margin, MUTED)
    y += 40

    if has_votes:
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

        # Three columns: numeric totals, then per-party breakdown below each
        col_gap = 24
        col_w = (bar_width - 2 * col_gap) / 3
        col_x = [margin, margin + col_w + col_gap, margin + 2 * (col_w + col_gap)]

        totals = [args.votes_for, args.votes_against, did_not_vote]
        labels = ["ΥΠΕΡ", "ΚΑΤΑ", args.col3_label]
        colors = [FOR_COLOR, AGAINST_COLOR, ABSTAIN_COLOR]
        for cx, num, label, color in zip(col_x, totals, labels, colors):
            draw.text((cx, y), str(num), font=f_vote_num, fill=color)
        y += 56

        f_col_header = font(BOLD, 24)
        f_party_name = font(REGULAR, 26)
        f_col_note = font(REGULAR, 22)

        for_parties = parse_party_list(args.for_parties)
        against_parties = parse_party_list(args.against_parties)
        notvoted_parties = parse_party_list(args.notvoted_parties)

        col_bottoms = [
            draw_party_column(
                img, draw, col_x[0], y, col_w, labels[0], colors[0],
                for_parties, args.for_note, f_col_header, f_party_name, f_col_note,
            ),
            draw_party_column(
                img, draw, col_x[1], y, col_w, labels[1], colors[1],
                against_parties, args.against_note, f_col_header, f_party_name, f_col_note,
            ),
            draw_party_column(
                img, draw, col_x[2], y, col_w, labels[2], colors[2],
                notvoted_parties, args.notvoted_note, f_col_header, f_party_name, f_col_note,
            ),
        ]

        content_bottom = max(col_bottoms) + 40
        divider_x1 = int(col_x[1] - col_gap / 2)
        divider_x2 = int(col_x[2] - col_gap / 2)
        draw.line([(divider_x1, y), (divider_x1, content_bottom)], fill=(210, 208, 200), width=2)
        draw.line([(divider_x2, y), (divider_x2, content_bottom)], fill=(210, 208, 200), width=2)

        img = img.crop((0, 0, WIDTH, content_bottom))

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    img.save(args.out)
    print(f"Saved: {args.out}")


if __name__ == "__main__":
    main()
