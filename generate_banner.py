#!/usr/bin/env python3
"""Generate calm, simple, theme-aware hero banners (dark.svg and light.svg)."""

import html
import os
import xml.etree.ElementTree as ET
from PIL import Image, ImageEnhance, ImageOps

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROFILE_PATH = os.path.join(BASE_DIR, "profile.jpg")
SANS_FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO_FONT = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "dark": {
        "outer_bg": "#0D1117",
        "card_bg": "#131A22",
        "card_border": "rgba(110,193,188,0.25)",
        "inner_bg": "#0F151C",
        "portrait_grad": ("#6EC1BC", "#E6EDF3"),
        "portrait_border": "rgba(110,193,188,0.40)",
        "teal": "#6EC1BC",
        "green": "#52B788",
        "text": "#E6EDF3",
        "muted": "#8B949E",
        "dim": "#52606D",
        "divider": "rgba(139,148,158,0.16)",
        "pill_bg": "rgba(82,183,136,0.12)",
        "pill_border": "rgba(82,183,136,0.35)",
        "chip_bg": "#17202A",
        "chip_border": "rgba(110,193,188,0.22)",
        "grid_dot": "rgba(110,193,188,0.06)",
    },
    "light": {
        "outer_bg": "#F6F8FA",
        "card_bg": "#FFFFFF",
        "card_border": "rgba(42,138,132,0.26)",
        "inner_bg": "#F1F5F8",
        "portrait_grad": ("#1F2328", "#2A8A84"),
        "portrait_border": "rgba(42,138,132,0.38)",
        "teal": "#2A8A84",
        "green": "#2D8A5E",
        "text": "#1F2328",
        "muted": "#57606A",
        "dim": "#8C959F",
        "divider": "rgba(31,35,40,0.10)",
        "pill_bg": "rgba(45,138,94,0.10)",
        "pill_border": "rgba(45,138,94,0.30)",
        "chip_bg": "#F3F7F8",
        "chip_border": "rgba(42,138,132,0.22)",
        "grid_dot": "rgba(42,138,132,0.06)",
    },
}


def build_dither_paths(image_path: str, target_w: int = 234, target_h: int = 278) -> tuple[str, str]:
    """Crop profile photo and build crisp Floyd-Steinberg dithered SVG paths."""
    img = Image.open(image_path).convert("RGB")
    w, h = img.size
    target_ratio = target_w / target_h
    if (w / h) > target_ratio:
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        crop = img.crop((left, 0, left + new_w, h))
    else:
        new_h = int(w / target_ratio)
        top = max(0, (h - new_h) // 4)
        crop = img.crop((0, top, w, top + new_h))
    crop = crop.resize((target_w, target_h), Image.Resampling.LANCZOS)
    gray = ImageOps.grayscale(crop)

    def encode_runs(contrast: float, sharpness: float, fg: int) -> str:
        enhanced = ImageEnhance.Contrast(gray).enhance(contrast)
        enhanced = ImageEnhance.Sharpness(enhanced).enhance(sharpness)
        dithered = enhanced.convert("1", dither=Image.Dither.FLOYDSTEINBERG)
        pixels = dithered.load()
        runs = []
        for y in range(target_h):
            in_run = False
            start_x = 0
            for x in range(target_w):
                if pixels[x, y] == fg:
                    if not in_run:
                        in_run = True
                        start_x = x
                elif in_run:
                    runs.append(f"M{start_x} {y}h{x - start_x}v1h-{x - start_x}z")
                    in_run = False
            if in_run:
                runs.append(f"M{start_x} {y}h{target_w - start_x}v1h-{target_w - start_x}z")
        return "".join(runs)

    return encode_runs(1.30, 1.25, 255), encode_runs(1.25, 1.25, 0)


def chip(x: int, y: int, w: int, icon_svg: str, label: str, t: dict) -> str:
    return (
        f'<g transform="translate({x},{y})">'
        f'<rect width="{w}" height="34" rx="8" fill="{t["chip_bg"]}" stroke="{t["chip_border"]}" stroke-width="1"/>'
        f'<g transform="translate(12,9)">{icon_svg}</g>'
        f'<text x="34" y="21.5" font-family="{SANS_FONT}" font-size="12" font-weight="600" fill="{t["text"]}">{html.escape(label)}</text>'
        f"</g>"
    )


def build_svg(theme_name: str, dither_d: str) -> str:
    t = THEMES[theme_name]

    briefcase_icon = (
        f'<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="{t["teal"]}" '
        f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        f'<rect x="2" y="7" width="20" height="14" rx="2"/>'
        f'<path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/></svg>'
    )
    code_icon = (
        f'<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="{t["green"]}" '
        f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        f'<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>'
    )
    compass_icon = (
        f'<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="{t["teal"]}" '
        f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/>'
        f'<circle cx="12" cy="10" r="3"/></svg>'
    )

    chips = "\n".join([
        chip(304, 272, 220, briefcase_icon, "Intern @ IGP / AGI Group", t),
        chip(538, 272, 294, code_icon, "Laravel • React • TypeScript • Go", t),
        chip(846, 272, 198, compass_icon, "Karawang, Indonesia", t),
    ])

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 344" width="100%" height="100%" role="img" aria-label="Muhammad Farras Subahan Profile Banner">
<defs>
  <linearGradient id="portrait_grad" x1="0%" y1="0%" x2="0%" y2="100%">
    <stop offset="0%" stop-color="{t['portrait_grad'][0]}"/>
    <stop offset="100%" stop-color="{t['portrait_grad'][1]}"/>
  </linearGradient>
  <linearGradient id="accent_line" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="{t['teal']}"/>
    <stop offset="100%" stop-color="{t['green']}"/>
  </linearGradient>
  <clipPath id="avatar_clip">
    <rect x="0" y="0" width="234" height="278" rx="14"/>
  </clipPath>
  <clipPath id="card_clip">
    <rect x="6" y="6" width="1168" height="332" rx="14"/>
  </clipPath>
  <pattern id="subtle_dots" width="20" height="20" patternUnits="userSpaceOnUse">
    <circle cx="2" cy="2" r="1" fill="{t['grid_dot']}"/>
  </pattern>
</defs>

<rect width="1180" height="344" rx="16" fill="{t['outer_bg']}"/>
<g clip-path="url(#card_clip)">
  <rect x="6" y="6" width="1168" height="332" fill="{t['card_bg']}"/>
  <rect x="6" y="6" width="1168" height="332" fill="url(#subtle_dots)"/>
  <rect x="6" y="6" width="1168" height="3.5" fill="url(#accent_line)" opacity="0.85"/>
</g>
<rect x="6" y="6" width="1168" height="332" rx="14" fill="none" stroke="{t['card_border']}" stroke-width="1.2"/>

<!-- LEFT: CLEAN FRAMED PORTRAIT -->
<g transform="translate(36, 33)">
  <rect width="234" height="278" rx="14" fill="{t['inner_bg']}" stroke="{t['portrait_border']}" stroke-width="1.2"/>
  <g clip-path="url(#avatar_clip)" fill="url(#portrait_grad)" opacity="0.95">
    <path d="{dither_d}"/>
  </g>
</g>

<!-- RIGHT: CLEAN INTRO & HIGHLIGHTS -->
<g>
  <!-- Status pill + handle -->
  <rect x="304" y="38" width="222" height="28" rx="14" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1"/>
  <circle cx="321" cy="52" r="4" fill="{t['green']}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.4s" repeatCount="indefinite"/>
  </circle>
  <text x="333" y="56" font-family="{MONO_FONT}" font-size="11" font-weight="600" fill="{t['green']}">Open for Collaboration</text>
  <text x="1140" y="56" text-anchor="end" font-family="{MONO_FONT}" font-size="12" fill="{t['dim']}">@Farrassubahan</text>

  <!-- Name & role -->
  <text x="304" y="110" font-family="{SANS_FONT}" font-size="33" font-weight="700" letter-spacing="-0.4" fill="{t['text']}">Muhammad Farras Subahan</text>
  <text x="304" y="140" font-family="{MONO_FONT}" font-size="15.5" font-weight="600" fill="{t['teal']}">Backend &amp; Full-Stack Web Developer</text>

  <line x1="304" y1="162" x2="1140" y2="162" stroke="{t['divider']}" stroke-width="1"/>

  <!-- Concise bio -->
  <text x="304" y="196" font-family="{SANS_FONT}" font-size="14.5" fill="{t['muted']}">Informatics Student at Universitas Buana Perjuangan Karawang &amp; Web Developer Intern at IGP / AGI Group.</text>
  <text x="304" y="221" font-family="{SANS_FONT}" font-size="14.5" fill="{t['muted']}">Building scalable Laravel systems, clean database schemas, and modern responsive web applications.</text>

  <!-- Bottom info chips -->
  {chips}
</g>
</svg>
"""


def main() -> None:
    dither_dark, dither_light = build_dither_paths(PROFILE_PATH)
    for theme_name, fname, dither_d in (
        ("dark", "dark.svg", dither_dark),
        ("light", "light.svg", dither_light),
    ):
        svg = build_svg(theme_name, dither_d)
        ET.fromstring(svg)
        with open(os.path.join(BASE_DIR, fname), "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"Generated {fname} ({len(svg) // 1024} KB)")


if __name__ == "__main__":
    main()
