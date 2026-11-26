"""Compose the World Desk edition from the original art and the story ledger."""

import json
import os
from functools import cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parent
FONTS = Path(os.environ.get("NEWS_FONTS", "C:/Windows/Fonts"))
EDITION = json.loads((ROOT / "edition.json").read_text(encoding="utf-8"))
PAPER = "#f8f2e6"
INK = "#172526"
RUST = "#a33125"
TEAL = "#175e5b"
SLATE = "#3e514b"
LINE = "#c2b7a3"
PANEL = "#ede6d6"
WHITE = "#fffbef"

PAGE = Image.new("RGB", (1024, 1024), PAPER)
DRAW = ImageDraw.Draw(PAGE)
MARGIN = 24
COLUMN = 320
GAP = 8


@cache
def font(family, size):
    names = {
        "serif": "cambriab.ttf",
        "condensed": "ARIALNB.TTF",
        "sans": "segoeui.ttf",
        "bold": "segoeuib.ttf",
    }
    return ImageFont.truetype(FONTS / names[family], size)


def text(x, y, words, family, size, colour=INK, limit=None):
    face = font(family, size)
    width = DRAW.textlength(words, font=face)
    if limit is not None and width > limit:
        raise ValueError(f"{words!r} takes {width:.1f}px in a {limit}px column")
    DRAW.text((x, y), words, font=face, fill=colour, anchor="lt")
    return width


def column(index):
    return MARGIN + index * (COLUMN + GAP)


def masthead():
    text(MARGIN, 18, "WORLD DESK  /  WEDNESDAY", "bold", 19, TEAL)
    total = len(EDITION["leads"]) + len(EDITION["dispatches"])
    total += sum(len(desk["stories"]) for group in EDITION["desks"] for desk in group)
    desks = sum(len(group) for group in EDITION["desks"])
    summary = f"{total} STORIES  ·  {desks} NEWS DESKS"
    width = DRAW.textlength(summary, font=font("bold", 19))
    text(1000 - width, 18, summary, "bold", 19, TEAL)

    month_width = text(MARGIN - 2, 42, "25 November", "serif", 96)
    text(MARGIN + month_width + 18, 42, "2026", "serif", 96, RUST, 260)
    DRAW.line((MARGIN, 122, 1000, 122), fill=INK, width=3)


def leads():
    with Image.open(ROOT / "assets" / "lead-art.jpg") as sheet:
        panel = sheet.width // 3
        crop_bias = (0.72, 0.49, 0.63)
        for index, story in enumerate(EDITION["leads"]):
            x = column(index)
            start = index * panel
            tile = sheet.crop((start, 0, start + panel, sheet.height))
            picture = ImageOps.fit(
                tile, (COLUMN, 149), Image.Resampling.LANCZOS,
                centering=(0.5, crop_bias[index]),
            )
            PAGE.paste(picture, (x, 130))

            badge_face = font("bold", 21)
            badge_width = DRAW.textlength(story["number"], font=badge_face)
            DRAW.rectangle((x, 246, x + badge_width + 19, 278), fill=INK)
            text(x + 9, 252, story["number"], "bold", 21, WHITE)

            text(x, 288, story["label"], "condensed", 17, TEAL)
            flag_width = DRAW.textlength(story["status"], font=font("condensed", 16))
            badge_colour = RUST if story["status"] == "PROPOSED" else TEAL
            DRAW.rectangle((x + COLUMN - flag_width - 14, 284, x + COLUMN, 306), fill=badge_colour)
            text(x + COLUMN - flag_width - 7, 288, story["status"], "condensed", 16, WHITE)
            text(x, 316, story["title"], "serif", 32, limit=COLUMN)
            for line_index, line in enumerate(story["deck"]):
                text(x, 354 + line_index * 20, line, "sans", 17, SLATE, COLUMN)


def timeline():
    DRAW.rectangle((MARGIN, 400, 1000, 434), fill=INK)
    text(35, 409, "UTC", "bold", 18, "#f3ab70")
    for index, (time, label) in enumerate(EDITION["timeline"]):
        x = 91 + index * 181
        DRAW.line((x - 9, 410, x - 9, 424), fill="#657672", width=1)
        time_width = text(x, 409, time, "bold", 17, "#f3ab70")
        text(x + time_width + 7, 409, label, "condensed", 17, WHITE, 122)


def spot(kind):
    tile = Image.new("RGB", (56, 50), PANEL)
    art = ImageDraw.Draw(tile)
    art.ellipse((4, 1, 52, 49), fill="#d9decc")
    if kind == "power":
        art.line([(12, 44), (24, 9), (36, 44)], fill=INK, width=3)
        art.line([(15, 24), (33, 24)], fill=INK, width=3)
        art.line([(17, 35), (31, 35)], fill=INK, width=3)
        art.polygon([(40, 11), (32, 27), (41, 27), (35, 43), (49, 23), (40, 23)], fill=RUST)
    elif kind == "city":
        art.rectangle((11, 24, 20, 43), fill=TEAL)
        art.rectangle((22, 16, 36, 43), fill=INK)
        art.rectangle((38, 28, 49, 43), fill=TEAL)
        art.ellipse((38, 7, 47, 16), fill=RUST)
        for x in (25, 31):
            for y in (22, 29, 36):
                art.rectangle((x, y, x + 2, y + 2), fill=WHITE)
    elif kind == "mine":
        art.polygon([(7, 39), (19, 17), (27, 9), (49, 39)], fill="#6d5740")
        art.ellipse((19, 25, 36, 42), fill=INK)
        art.rectangle((19, 33, 36, 44), fill=INK)
        art.line([(6, 40), (13, 38), (21, 42), (29, 40), (38, 41), (49, 39)], fill=TEAL, width=4)
        art.line([(12, 47), (43, 47)], fill=TEAL, width=2)
    elif kind == "tanker":
        art.polygon([(34, 30), (39, 14), (44, 20), (46, 7), (53, 27), (48, 33)], fill=RUST)
        art.rounded_rectangle((8, 24, 39, 36), radius=4, fill=INK)
        art.rectangle((39, 29, 48, 36), fill=INK)
        art.ellipse((12, 34, 22, 44), fill=INK)
        art.ellipse((36, 34, 46, 44), fill=INK)
    elif kind == "shirt":
        art.polygon([(21, 10), (10, 16), (12, 27), (19, 25), (17, 42), (39, 42),
                     (37, 25), (44, 27), (46, 16), (35, 10), (32, 16), (24, 16)], fill=TEAL)
        art.line([(24, 29), (32, 29)], fill=WHITE, width=2)
        art.line([(28, 25), (28, 33)], fill=WHITE, width=2)
    elif kind == "islands":
        art.arc((6, 5, 51, 44), 185, 351, fill=RUST, width=2)
        art.polygon([(8, 32), (15, 23), (23, 33), (20, 37), (8, 38)], fill=TEAL)
        art.polygon([(30, 34), (36, 26), (42, 25), (51, 34), (45, 38), (31, 39)], fill=INK)
        art.line([(9, 43), (46, 43)], fill=TEAL, width=2)
    elif kind == "door":
        art.rectangle((11, 10, 33, 43), outline=INK, width=3)
        art.polygon([(15, 15), (29, 11), (29, 41), (15, 45)], fill=TEAL)
        art.line([(31, 28), (49, 28)], fill=RUST, width=4)
        art.line([(42, 21), (49, 28), (42, 35)], fill=RUST, width=4)
    elif kind == "meter":
        art.arc((9, 10, 47, 49), 180, 360, fill=INK, width=4)
        art.line([(12, 31), (44, 31)], fill=TEAL, width=3)
        art.line([(27, 30), (37, 17)], fill=RUST, width=4)
        art.ellipse((24, 26, 31, 33), fill=INK)
    elif kind == "health":
        art.rounded_rectangle((10, 18, 46, 42), radius=5, fill=TEAL)
        art.rounded_rectangle((20, 9, 36, 23), radius=3, outline=TEAL, width=3)
        art.rectangle((25, 22, 30, 37), fill=WHITE)
        art.rectangle((20, 27, 35, 32), fill=WHITE)
    else:
        raise ValueError(f"Unknown dispatch illustration: {kind}")
    return tile


def dispatches():
    for index, story in enumerate(EDITION["dispatches"]):
        row, col = divmod(index, 3)
        x = column(col)
        y = 445 + row * 64
        DRAW.rectangle((x, y, x + COLUMN - 1, y + 59), fill=PANEL)
        PAGE.paste(spot(story["icon"]), (x + 4, y + 5))
        start = x + 67
        text(start, y + 5, story["label"], "condensed", 15, TEAL, 244)
        text(start, y + 19, story["title"], "condensed", 23, limit=244)
        text(start, y + 42, story["deck"], "sans", 15, SLATE, 244)


def desks():
    colours = ("#315d63", "#866238", "#4f6265", "#385a7a", "#536139",
               "#8d412f", "#795639", "#385f56", "#4b6287")
    for col, group in enumerate(EDITION["desks"]):
        x = column(col)
        y = 644
        for index, desk in enumerate(group):
            colour = colours[col * 3 + index]
            DRAW.rectangle((x, y, x + COLUMN - 1, y + 20), fill=colour)
            count = str(len(desk["stories"]))
            text(x + 8, y + 2, desk["region"], "bold", 16, WHITE, COLUMN - 30)
            text(x + COLUMN - 18, y + 2, count, "bold", 16, WHITE)
            y += 24
            for words, _source in desk["stories"]:
                DRAW.ellipse((x + 4, y + 6, x + 8, y + 10), fill=colour)
                text(x + 15, y + 1, words, "condensed", 20, limit=COLUMN - 17)
                y += 20
            y += 5


def footer():
    DRAW.line((MARGIN, 953, 1000, 953), fill=LINE, width=2)
    text(MARGIN, 964, "DATE CHECK", "bold", 16, RUST)
    text(135, 963, "25 Nov events or first reports. Huawei verdict and Chen probe belong to 24 Nov.",
         "sans", 16, INK, 865)
    text(MARGIN, 988, "SOURCES", "bold", 16, TEAL)
    text(135, 987, "USTR, CMSA, AP, Reuters, Ofgem, BEA, ABS, ESA, UN and local reporters. Original illustrations.",
         "sans", 15, SLATE, 865)


def render():
    masthead()
    leads()
    timeline()
    dispatches()
    desks()
    footer()
    output = ROOT / "entry.png"
    PAGE.save(output, optimize=True)
    if output.stat().st_size > 1_048_576:
        indexed = PAGE.quantize(colors=224, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        indexed.save(output, optimize=True)
    if output.stat().st_size > 1_048_576:
        raise ValueError("Rendered cover exceeds 1 MiB")
    return output


if __name__ == "__main__":
    print(render().name)
