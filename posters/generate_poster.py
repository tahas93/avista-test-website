#!/usr/bin/env python3
"""Generate Instagram posters for Khergam Adivasi Monsoon Big Bash Dhamaka 2026."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH = 1080
HEIGHT = 1350

MAROON = (122, 27, 46)
MAROON_DARK = (74, 12, 24)
GOLD = (212, 175, 55)
CREAM = (255, 248, 235)
WHITE = (255, 255, 255)
PLACEHOLDER_BG = (28, 10, 16)

EVENT_TITLE = "Khergam Adivasi\nMonsoon Big Bash\nDhamaka 2026"

ROLES = {
    "all-india-icon": "ALL INDIA ICON PLAYER",
    "gujarat-icon": "GUJARAT ICON PLAYER",
    "team-owner": "TEAM OWNER",
}


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def draw_tribal_border(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], color: tuple[int, int, int]) -> None:
    x1, y1, x2, y2 = box
    step = 18
    for x in range(x1, x2, step):
        draw.polygon([(x, y1), (x + step // 2, y1 + 10), (x + step, y1)], fill=color)
        draw.polygon([(x, y2), (x + step // 2, y2 - 10), (x + step, y2)], fill=color)
    for y in range(y1, y2, step):
        draw.polygon([(x1, y), (x1 + 10, y + step // 2), (x1, y + step)], fill=color)
        draw.polygon([(x2, y), (x2 - 10, y + step // 2), (x2, y + step)], fill=color)


def fit_image(image: Image.Image, max_w: int, max_h: int) -> Image.Image:
    image = image.convert("RGBA")
    ratio = min(max_w / image.width, max_h / image.height)
    size = (max(1, int(image.width * ratio)), max(1, int(image.height * ratio)))
    return image.resize(size, Image.Resampling.LANCZOS)


def paste_centered(base: Image.Image, overlay: Image.Image, box: tuple[int, int, int, int]) -> None:
    x1, y1, x2, y2 = box
    fitted = fit_image(overlay, x2 - x1, y2 - y1)
    ox = x1 + ((x2 - x1) - fitted.width) // 2
    oy = y1 + ((y2 - y1) - fitted.height) // 2
    base.paste(fitted, (ox, oy), fitted)


def draw_wrapped_centered(
    draw: ImageDraw.ImageDraw,
    text: str,
    box: tuple[int, int, int, int],
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
) -> None:
    x1, y1, x2, y2 = box
    lines = text.split("\n")
    line_height = font.size + 6
    total_h = len(lines) * line_height
    y = y1 + max(0, (y2 - y1 - total_h) // 2)
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        x = x1 + (x2 - x1 - tw) // 2
        draw.text((x, y), line, font=font, fill=fill)
        y += line_height


def draw_player_placeholder(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(box, radius=24, fill=PLACEHOLDER_BG, outline=GOLD, width=4)
    draw_tribal_border(draw, (x1 + 8, y1 + 8, x2 - 8, y2 - 8), MAROON)

    cx = (x1 + x2) // 2
    cy = (y1 + y2) // 2 - 40
    head_r = 70
    draw.ellipse((cx - head_r, cy - 130, cx + head_r, cy + 10), outline=GOLD, width=4)
    draw.arc((cx - 120, cy + 20, cx + 120, cy + 260), start=200, end=340, fill=GOLD, width=4)

    label_font = load_font(34, bold=True)
    sub_font = load_font(24)
    label = "PLAYER PHOTO"
    sub = "Add image here"
    lb = draw.textbbox((0, 0), label, font=label_font)
    sb = draw.textbbox((0, 0), sub, font=sub_font)
    draw.text((cx - (lb[2] - lb[0]) // 2, y2 - 120), label, font=label_font, fill=GOLD)
    draw.text((cx - (sb[2] - sb[0]) // 2, y2 - 75), sub, font=sub_font, fill=CREAM)


def create_background() -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), MAROON_DARK)
    draw = ImageDraw.Draw(img)

    for y in range(HEIGHT):
        blend = y / HEIGHT
        color = (
            int(MAROON_DARK[0] * (1 - blend) + MAROON[0] * blend),
            int(MAROON_DARK[1] * (1 - blend) + MAROON[1] * blend),
            int(MAROON_DARK[2] * (1 - blend) + MAROON[2] * blend),
        )
        draw.line([(0, y), (WIDTH, y)], fill=color)

    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    for x in range(0, WIDTH, 80):
        for y in range(0, HEIGHT, 80):
            odraw.ellipse((x + 20, y + 20, x + 28, y + 28), fill=(255, 255, 255, 18))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    return img


def generate_poster(
    role_key: str,
    role_label: str,
    assets_dir: Path,
    output_dir: Path,
    player_image: Path | None = None,
) -> Path:
    img = create_background()
    draw = ImageDraw.Draw(img)

    header_h = 250
    draw.rectangle((0, 0, WIDTH, header_h), fill=(0, 0, 0, 0))
    draw.rectangle((0, header_h - 6, WIDTH, header_h), fill=GOLD)

    auction_logo = Image.open(assets_dir / "auctionhero-logo.png")
    adivasi_logo = Image.open(assets_dir / "adivasi-logo.png")
    paste_centered(img, auction_logo, (30, 20, 250, 210))
    paste_centered(img, adivasi_logo, (830, 10, 1050, 220))

    title_font = load_font(30, bold=True)
    draw_wrapped_centered(draw, EVENT_TITLE, (250, 25, 830, 220), title_font, CREAM)

    photo_box = (70, 280, 1010, 1080)
    if player_image and player_image.exists():
        inner = Image.new("RGB", (photo_box[2] - photo_box[0], photo_box[3] - photo_box[1]), PLACEHOLDER_BG)
        paste_centered(inner, Image.open(player_image), (0, 0, inner.width, inner.height))
        rounded = Image.new("RGBA", inner.size, (0, 0, 0, 0))
        mask = Image.new("L", inner.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, inner.width, inner.height), radius=24, fill=255)
        rounded.paste(inner, (0, 0))
        img.paste(rounded, (photo_box[0], photo_box[1]), mask)
        border_draw = ImageDraw.Draw(img)
        border_draw.rounded_rectangle(photo_box, radius=24, outline=GOLD, width=4)
        draw_tribal_border(border_draw, (photo_box[0] + 8, photo_box[1] + 8, photo_box[2] - 8, photo_box[3] - 8), MAROON)
    else:
        draw_player_placeholder(draw, photo_box)

    footer_y1 = 1110
    draw.rectangle((0, footer_y1, WIDTH, HEIGHT), fill=MAROON_DARK)
    draw.rectangle((0, footer_y1, WIDTH, footer_y1 + 8), fill=GOLD)

    role_font = load_font(52, bold=True)
    role_bbox = draw.textbbox((0, 0), role_label, font=role_font)
    role_x = (WIDTH - (role_bbox[2] - role_bbox[0])) // 2
    role_y = footer_y1 + 55
    draw.text((role_x + 3, role_y + 3), role_label, font=role_font, fill=(20, 5, 10))
    draw.text((role_x, role_y), role_label, font=role_font, fill=GOLD)

    cricket_font = load_font(24)
    cricket_text = "CRICKET TOURNAMENT  •  KHERGAM"
    cb = draw.textbbox((0, 0), cricket_text, font=cricket_font)
    draw.text(((WIDTH - (cb[2] - cb[0])) // 2, footer_y1 + 135), cricket_text, font=cricket_font, fill=CREAM)

    output_dir.mkdir(parents=True, exist_ok=True)
    suffix = "blank" if player_image is None else player_image.stem
    out = output_dir / f"{role_key}-{suffix}.png"
    img.save(out, "PNG", optimize=True)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate cricket event Instagram posters")
    parser.add_argument("--assets", type=Path, default=Path(__file__).parent / "assets")
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "output")
    parser.add_argument("--role", choices=list(ROLES.keys()), help="Generate one role only")
    parser.add_argument("--player-image", type=Path, help="Optional player image to insert")
    args = parser.parse_args()

    roles = {args.role: ROLES[args.role]} if args.role else ROLES
    for key, label in roles.items():
        out = generate_poster(key, label, args.assets, args.output, args.player_image)
        print(f"Created: {out}")


if __name__ == "__main__":
    main()
