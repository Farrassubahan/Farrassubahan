#!/usr/bin/env python3
"""Generate theme-aware hero banners (dark.svg and light.svg) from profile.jpg."""

import html
import os
import xml.etree.ElementTree as ET
from PIL import Image, ImageEnhance, ImageOps

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROFILE_PATH = os.path.join(BASE_DIR, "profile.jpg")
KEY_TIMES_5 = "0;0.18;0.20;0.38;0.40;0.58;0.60;0.78;0.80;0.98;1"
MONO_FONT = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "dark": {
        "bg_stops": ("#030712", "#0B0F17", "#0F172A"),
        "accent_stops": ("#22D3EE", "#818CF8", "#C084FC"),
        "panel_bg": "#0B0F17",
        "panel_opacity": "0.85",
        "border_top": ("#22D3EE", "0.45"),
        "border_bot": ("#818CF8", "0.12"),
        "divider": "rgba(148,163,184,0.12)",
        "grid_stroke": "rgba(148,163,184,0.04)",
        "avatar_stops": ("#22D3EE", "#F8FAFC"),
        "avatar_bg": "#0B0F17",
        "avatar_stroke": "#22D3EE",
        "badge_bg": "#030712",
        "primary": "#22D3EE",
        "text": "#F8FAFC",
        "muted": "#94A3B8",
        "dots": "rgba(148,163,184,0.35)",
        "status_bg": "#030712",
        "status_color": "#10B981",
        "slide_bg": "#0F172A",
        "slide_sub": "#E2E8F0",
        "laravel_color": "#FB7185",
        "laravel_pill": "#030712",
        "js_color": "#F7DF1E",
        "js_title": "#F7DF1E",
        "js_pill": "#030712",
        "go_color": "#38BDF8",
        "go_accent": "#FACC15",
        "go_pill": "#030712",
        "db_color": "#34D399",
        "db_accent": "#22D3EE",
        "db_pill": "#030712",
    },
    "light": {
        "bg_stops": ("#F8FAFC", "#F1F5F9", "#E2E8F0"),
        "accent_stops": ("#0284C7", "#6366F1", "#9333EA"),
        "panel_bg": "#FFFFFF",
        "panel_opacity": "0.92",
        "border_top": ("#0284C7", "0.50"),
        "border_bot": ("#6366F1", "0.20"),
        "divider": "rgba(15,23,42,0.08)",
        "grid_stroke": "rgba(15,23,42,0.05)",
        "avatar_stops": ("#0F172A", "#334155"),
        "avatar_bg": "#F8FAFC",
        "avatar_stroke": "#0284C7",
        "badge_bg": "#FFFFFF",
        "primary": "#0284C7",
        "text": "#0F172A",
        "muted": "#475569",
        "dots": "rgba(15,23,42,0.25)",
        "status_bg": "#F0FDF4",
        "status_color": "#16A34A",
        "slide_bg": "#FFFFFF",
        "slide_sub": "#1E293B",
        "laravel_color": "#E11D48",
        "laravel_pill": "#FFF1F2",
        "js_color": "#F7DF1E",
        "js_title": "#CA8A04",
        "js_pill": "#FEFCE8",
        "go_color": "#0284C7",
        "go_accent": "#EAB308",
        "go_pill": "#F0F9FF",
        "db_color": "#059669",
        "db_accent": "#0284C7",
        "db_pill": "#ECFDF5",
    },
}


def build_dither_paths(image_path: str) -> tuple[str, str]:
    """Crop profile photo to 300x360 and build Floyd-Steinberg dithered SVG paths."""
    img = Image.open(image_path).convert("RGB")
    w, h = img.size
    target_ratio = 300 / 360
    if (w / h) > target_ratio:
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        crop = img.crop((left, 0, left + new_w, h))
    else:
        new_h = int(w / target_ratio)
        top = max(0, (h - new_h) // 3)
        crop = img.crop((0, top, w, top + new_h))
    crop = crop.resize((300, 360), Image.Resampling.LANCZOS)
    gray = ImageOps.grayscale(crop)

    def encode_runs(contrast: float, sharpness: float, foreground_val: int) -> str:
        enhanced = ImageEnhance.Contrast(gray).enhance(contrast)
        enhanced = ImageEnhance.Sharpness(enhanced).enhance(sharpness)
        dithered = enhanced.convert("1", dither=Image.Dither.FLOYDSTEINBERG)
        pixels = dithered.load()
        runs = []
        for y in range(360):
            in_run = False
            start_x = 0
            for x in range(300):
                if pixels[x, y] == foreground_val:
                    if not in_run:
                        in_run = True
                        start_x = x
                elif in_run:
                    runs.append(f"M{start_x} {y}h{x - start_x}v1h-{x - start_x}z")
                    in_run = False
            if in_run:
                runs.append(f"M{start_x} {y}h{300 - start_x}v1h-{300 - start_x}z")
        return "".join(runs)

    return encode_runs(1.35, 1.3, 255), encode_runs(1.25, 1.25, 0)


def build_slides(t: dict, dither_d: str) -> str:
    """Build 5 rotating terminal slides for the left profile panel."""
    py_blue = (
        "M49.6 1.5c-12.7 0-21.8 5.6-21.8 16.4v12.2h22.2v3.1H20.7C9.3 33.2 0 42.5 "
        "0 54c0 11.4 9.6 20.3 20.7 20.3h7.2v-9.8c0-11.8 9.9-21.4 21.7-21.4h22.2V30.5"
        "c0-10.8-9.1-16.4-21.8-16.4h-.4zm-11.8 8.6c2.4 0 4.3 1.9 4.3 4.3 0 2.4-1.9 "
        "4.3-4.3 4.3-2.4 0-4.3-1.9-4.3-4.3 0-2.4 1.9-4.3 4.3-4.3z"
    )
    py_yellow = (
        "M50.4 98.5c12.7 0 21.8-5.6 21.8-16.4V69.9H50V66.8h29.3c11.4 0 20.7-9.3 "
        "20.7-20.8 0-11.4-9.6-20.3-20.7-20.3h-7.2v9.8c0 11.8-9.9 21.4-21.7 21.4H28.2"
        "v12.6c0 10.8 9.1 16.4 21.8 16.4h.4zm11.8-8.6c-2.4 0-4.3-1.9-4.3-4.3 0-2.4 "
        "1.9-4.3 4.3-4.3 2.4 0 4.3 1.9 4.3 4.3 0 2.4-1.9 4.3-4.3 4.3z"
    )
    return f"""
    <!-- SLIDE 1: PROFILE PORTRAIT -->
    <g id="slide-photo">
      <animate attributeName="opacity" values="1;1;0;0;0;0;0;0;0;0;1" keyTimes="{KEY_TIMES_5}" dur="20s" repeatCount="indefinite"/>
      <rect x="0" y="0" width="300" height="360" rx="10" fill="{t['avatar_bg']}" stroke="{t['avatar_stroke']}" stroke-width="1.5" stroke-dasharray="8 4" opacity="0.7"/>
      <g fill="url(#avatar-glow)" opacity="0.95">
        <path d="{dither_d}"/>
      </g>
      <rect x="12" y="324" width="276" height="26" rx="6" fill="{t['badge_bg']}" fill-opacity="0.92" stroke="{t['avatar_stroke']}" stroke-width="1"/>
      <text x="150" y="341" text-anchor="middle" fill="{t['primary']}" font-size="9.5" font-weight="700" letter-spacing="1.1">MUHAMMAD FARRAS SUBAHAN</text>
    </g>

    <!-- SLIDE 2: PHP / LARAVEL -->
    <g id="slide-laravel">
      <animate attributeName="opacity" values="0;0;1;1;0;0;0;0;0;0;0" keyTimes="{KEY_TIMES_5}" dur="20s" repeatCount="indefinite"/>
      <rect x="0" y="0" width="300" height="360" rx="10" fill="{t['slide_bg']}" fill-opacity="0.95" stroke="{t['laravel_color']}" stroke-width="1.5" stroke-opacity="0.8"/>
      <path d="M20 20h260v320h-260z" fill="none" stroke="{t['laravel_color']}" stroke-width="0.6" stroke-opacity="0.22" stroke-dasharray="4 4"/>
      <g transform="translate(150, 108)">
        <ellipse cx="0" cy="0" rx="74" ry="44" fill="#4F5B93" stroke="{t['laravel_color']}" stroke-width="2.2"/>
        <text x="0" y="14" text-anchor="middle" fill="#FFFFFF" font-weight="900" font-size="40" letter-spacing="3">php</text>
      </g>
      <text x="150" y="212" text-anchor="middle" fill="{t['laravel_color']}" font-size="19" font-weight="800" letter-spacing="2">PHP / LARAVEL</text>
      <text x="150" y="240" text-anchor="middle" fill="{t['slide_sub']}" font-size="12.5" font-weight="600">Eloquent &#8226; MVC &#8226; REST APIs</text>
      <text x="150" y="264" text-anchor="middle" fill="{t['muted']}" font-size="11">Backend Systems &amp; Queue Workers</text>
      <rect x="40" y="295" width="220" height="26" rx="6" fill="{t['laravel_pill']}" stroke="{t['laravel_color']}" stroke-width="1" stroke-opacity="0.6"/>
      <text x="150" y="312" text-anchor="middle" fill="{t['laravel_color']}" font-size="11" font-weight="700" letter-spacing="1.5">&#9670; TECH STACK 01 &#9670;</text>
    </g>

    <!-- SLIDE 3: JAVASCRIPT / REACT -->
    <g id="slide-react">
      <animate attributeName="opacity" values="0;0;0;0;1;1;0;0;0;0;0" keyTimes="{KEY_TIMES_5}" dur="20s" repeatCount="indefinite"/>
      <rect x="0" y="0" width="300" height="360" rx="10" fill="{t['slide_bg']}" fill-opacity="0.95" stroke="{t['js_title']}" stroke-width="1.5" stroke-opacity="0.8"/>
      <path d="M20 20h260v320h-260z" fill="none" stroke="{t['js_title']}" stroke-width="0.6" stroke-opacity="0.22" stroke-dasharray="4 4"/>
      <g transform="translate(85, 45)">
        <rect x="0" y="0" width="130" height="130" rx="18" fill="{t['js_color']}"/>
        <text x="112" y="112" text-anchor="end" fill="#000000" font-weight="900" font-size="74">JS</text>
      </g>
      <text x="150" y="212" text-anchor="middle" fill="{t['js_title']}" font-size="18.5" font-weight="800" letter-spacing="1.6">JS / TYPESCRIPT</text>
      <text x="150" y="240" text-anchor="middle" fill="{t['slide_sub']}" font-size="12.5" font-weight="600">React &#8226; React Native &#8226; Vite</text>
      <text x="150" y="264" text-anchor="middle" fill="{t['muted']}" font-size="11">Tailwind CSS &#8226; Expo Mobile Apps</text>
      <rect x="40" y="295" width="220" height="26" rx="6" fill="{t['js_pill']}" stroke="{t['js_title']}" stroke-width="1" stroke-opacity="0.6"/>
      <text x="150" y="312" text-anchor="middle" fill="{t['js_title']}" font-size="11" font-weight="700" letter-spacing="1.5">&#9670; TECH STACK 02 &#9670;</text>
    </g>

    <!-- SLIDE 4: PYTHON / GO -->
    <g id="slide-py-go">
      <animate attributeName="opacity" values="0;0;0;0;0;0;1;1;0;0;0" keyTimes="{KEY_TIMES_5}" dur="20s" repeatCount="indefinite"/>
      <rect x="0" y="0" width="300" height="360" rx="10" fill="{t['slide_bg']}" fill-opacity="0.95" stroke="{t['go_color']}" stroke-width="1.5" stroke-opacity="0.8"/>
      <path d="M20 20h260v320h-260z" fill="none" stroke="{t['go_color']}" stroke-width="0.6" stroke-opacity="0.22" stroke-dasharray="4 4"/>
      <g transform="translate(90, 46) scale(1.2)">
        <path d="{py_blue}" fill="{t['go_color']}"/>
        <path d="{py_yellow}" fill="{t['go_accent']}"/>
      </g>
      <text x="150" y="212" text-anchor="middle" fill="{t['go_color']}" font-size="19" font-weight="800" letter-spacing="2">GO / PYTHON</text>
      <text x="150" y="240" text-anchor="middle" fill="{t['slide_sub']}" font-size="12.5" font-weight="600">Golang Stdlib &#8226; Automation</text>
      <text x="150" y="264" text-anchor="middle" fill="{t['muted']}" font-size="11">Cloud Data Plane &amp; Desktop Tools</text>
      <rect x="40" y="295" width="220" height="26" rx="6" fill="{t['go_pill']}" stroke="{t['go_color']}" stroke-width="1" stroke-opacity="0.6"/>
      <text x="150" y="312" text-anchor="middle" fill="{t['go_color']}" font-size="11" font-weight="700" letter-spacing="1.5">&#9670; TECH STACK 03 &#9670;</text>
    </g>

    <!-- SLIDE 5: DATABASES -->
    <g id="slide-db">
      <animate attributeName="opacity" values="0;0;0;0;0;0;0;0;1;1;0" keyTimes="{KEY_TIMES_5}" dur="20s" repeatCount="indefinite"/>
      <rect x="0" y="0" width="300" height="360" rx="10" fill="{t['slide_bg']}" fill-opacity="0.95" stroke="{t['db_color']}" stroke-width="1.5" stroke-opacity="0.8"/>
      <path d="M20 20h260v320h-260z" fill="none" stroke="{t['db_color']}" stroke-width="0.6" stroke-opacity="0.22" stroke-dasharray="4 4"/>
      <g transform="translate(150, 108)">
        <ellipse cx="0" cy="-34" rx="52" ry="18" fill="none" stroke="{t['db_accent']}" stroke-width="3.2"/>
        <path d="M-52 -34 v24 c0 10 23 18 52 18 s52-8 52-18 v-24" fill="none" stroke="{t['db_accent']}" stroke-width="3.2"/>
        <path d="M-52 -10 v24 c0 10 23 18 52 18 s52-8 52-18 v-24" fill="none" stroke="{t['db_color']}" stroke-width="3.2"/>
        <path d="M-52 14 v24 c0 10 23 18 52 18 s52-8 52-18 v-24" fill="none" stroke="{t['db_color']}" stroke-width="3.2"/>
      </g>
      <text x="150" y="212" text-anchor="middle" fill="{t['db_color']}" font-size="18" font-weight="800" letter-spacing="1.5">POSTGRES / MYSQL</text>
      <text x="150" y="240" text-anchor="middle" fill="{t['slide_sub']}" font-size="12.5" font-weight="600">Schema Design &#8226; Query Tuning</text>
      <text x="150" y="264" text-anchor="middle" fill="{t['muted']}" font-size="11">PostgreSQL &#8226; MySQL &#8226; SQLite</text>
      <rect x="40" y="295" width="220" height="26" rx="6" fill="{t['db_pill']}" stroke="{t['db_color']}" stroke-width="1" stroke-opacity="0.6"/>
      <text x="150" y="312" text-anchor="middle" fill="{t['db_color']}" font-size="11" font-weight="700" letter-spacing="1.5">&#9670; TECH STACK 04 &#9670;</text>
    </g>"""


def build_section_row(y: int, title: str, begin: float, t: dict, width: int = 74) -> str:
    """Render an animated SYSTEM.INFO section divider row."""
    dashes = "-" * max(4, width - len(title) - 1)
    safe_title = html.escape(title)
    return (
        f'<g opacity="0">'
        f'<animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="{begin:.2f}s" fill="freeze"/>'
        f'<text x="470" y="{y}" font-size="13.5" textLength="644" lengthAdjust="spacingAndGlyphs" xml:space="preserve">'
        f'<tspan fill="{t["muted"]}">{safe_title} </tspan><tspan fill="{t["dots"]}">{dashes}</tspan></text></g>'
    )


def build_spec_row(y: int, label: str, value: str, begin: float, t: dict, bold: bool = False, width: int = 74) -> str:
    """Render an animated SYSTEM.INFO key-value spec row with dotted leader."""
    dots_count = max(3, width - len(label) - len(value) - 2)
    dots = "." * dots_count
    weight = "700" if bold else "600"
    safe_label = html.escape(label)
    safe_value = html.escape(value)
    return (
        f'<g opacity="0">'
        f'<animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="{begin:.2f}s" fill="freeze"/>'
        f'<animateTransform attributeName="transform" type="translate" values="-8 0;0 0" dur="0.4s" begin="{begin:.2f}s" fill="freeze"/>'
        f'<text x="470" y="{y}" font-size="13.5" textLength="644" lengthAdjust="spacingAndGlyphs" xml:space="preserve">'
        f'<tspan fill="{t["primary"]}">{safe_label} </tspan>'
        f'<tspan fill="{t["dots"]}">{dots}</tspan>'
        f'<tspan fill="{t["text"]}" font-weight="{weight}"> {safe_value}</tspan></text></g>'
    )


def build_svg(theme_name: str, dither_d: str) -> str:
    """Build complete SVG markup for the given theme ('dark' or 'light')."""
    t = THEMES[theme_name]
    specs = "\n".join([
        build_section_row(112, "- Identification", 0.30, t),
        build_spec_row(135, "Subject", "Muhammad Farras Subahan", 0.42, t, bold=True),
        build_spec_row(158, "Role", "Backend & Full-Stack Developer", 0.54, t),
        build_spec_row(181, "Education", "UBP Karawang (Informatics)", 0.66, t),
        build_section_row(212, "- Capabilities & Tooling", 0.88, t),
        build_spec_row(235, "Experience", "Web Dev Intern @ IGP Group", 1.00, t),
        build_spec_row(258, "Core.Lang", "PHP, JS, TS, Go, Python", 1.12, t),
        build_spec_row(281, "Core.Backend", "Laravel, Native PHP, REST API", 1.24, t),
        build_spec_row(304, "Core.Frontend", "React, React Native, Tailwind", 1.36, t),
        build_spec_row(327, "Core.Database", "PostgreSQL, MySQL, SQLite", 1.48, t),
        build_spec_row(350, "ToolChain", "VS Code, Git, Laragon, Postman", 1.60, t),
        build_section_row(381, "- Contact & Connect", 1.82, t),
        build_spec_row(404, "Grid.GitHub", "@Farrassubahan", 1.94, t),
        build_spec_row(427, "Grid.LinkedIn", "muhammad-farras-subahan", 2.06, t),
        build_spec_row(450, "Grid.Instagram", "@r4s_is", 2.18, t),
        build_spec_row(473, "Grid.Status", "Open for Work & Freelance", 2.30, t),
    ])

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 610" width="100%" height="100%" role="img" aria-label="Muhammad Farras Subahan Profile Banner">
<defs>
<linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
<stop offset="0%" stop-color="{t['bg_stops'][0]}"/>
<stop offset="50%" stop-color="{t['bg_stops'][1]}"/>
<stop offset="100%" stop-color="{t['bg_stops'][2]}"/>
</linearGradient>
<linearGradient id="accent" x1="0%" y1="0%" x2="100%" y2="0%">
<stop offset="0%" stop-color="{t['accent_stops'][0]}"/>
<stop offset="50%" stop-color="{t['accent_stops'][1]}"/>
<stop offset="100%" stop-color="{t['accent_stops'][2]}"/>
</linearGradient>
<linearGradient id="panel-border" x1="0%" y1="0%" x2="0%" y2="100%">
<stop offset="0%" stop-color="{t['border_top'][0]}" stop-opacity="{t['border_top'][1]}"/>
<stop offset="100%" stop-color="{t['border_bot'][0]}" stop-opacity="{t['border_bot'][1]}"/>
</linearGradient>
<linearGradient id="avatar-glow" x1="0%" y1="0%" x2="0%" y2="100%">
<stop offset="0%" stop-color="{t['avatar_stops'][0]}"/>
<stop offset="100%" stop-color="{t['avatar_stops'][1]}"/>
</linearGradient>
<filter id="glow8" x="-50%" y="-50%" width="200%" height="200%">
<feGaussianBlur stdDeviation="8" result="blur"/>
</filter>
<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
<path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t['grid_stroke']}" stroke-width="1"/>
</pattern>
</defs>
<style>
text {{ font-family: {MONO_FONT}; }}
</style>
<rect width="1180" height="610" rx="20" fill="url(#bg)"/>
<rect width="1180" height="610" rx="20" fill="url(#grid)"/>

<!-- LEFT PANEL: SLIDESHOW -->
<g>
<rect x="36" y="36" width="390" height="538" rx="14" fill="{t['panel_bg']}" fill-opacity="{t['panel_opacity']}" stroke="url(#panel-border)" stroke-width="1.5"/>
<line x1="36" y1="80" x2="426" y2="80" stroke="{t['divider']}" stroke-width="1"/>
<circle cx="56" cy="58" r="4.5" fill="#EF4444" opacity="0.85"/>
<circle cx="72" cy="58" r="4.5" fill="#F59E0B" opacity="0.85"/>
<circle cx="88" cy="58" r="4.5" fill="#10B981" opacity="0.85"/>
<text x="231" y="63" font-size="11" fill="{t['muted']}" text-anchor="middle" letter-spacing="1">PROFILE // TERMINAL</text>

<g transform="translate(81, 100)">
{build_slides(t, dither_d)}
</g>

<g transform="translate(81, 480)">
  <rect x="0" y="0" width="300" height="34" rx="8" fill="{t['status_bg']}" stroke="{t['status_color']}" stroke-width="1" stroke-opacity="0.45"/>
  <circle cx="20" cy="17" r="4" fill="{t['status_color']}">
    <animate attributeName="opacity" values="1;0.4;1" dur="2s" repeatCount="indefinite"/>
  </circle>
  <text x="32" y="21" font-size="11" fill="{t['status_color']}" font-weight="700">ONLINE</text>
  <text x="85" y="21" font-size="11" fill="{t['muted']}">&#8226; Laravel &amp; Full-Stack</text>
</g>
</g>

<!-- RIGHT PANEL: METADATA & SPECS -->
<g>
<rect x="442" y="36" width="702" height="538" rx="14" fill="{t['panel_bg']}" fill-opacity="{t['panel_opacity']}" stroke="url(#panel-border)" stroke-width="1.5"/>
<line x1="442" y1="80" x2="1144" y2="80" stroke="{t['divider']}" stroke-width="1"/>
<text x="470" y="63" font-size="12" fill="{t['primary']}" font-weight="600" letter-spacing="1">&gt; SYSTEM.INFO</text>
<text x="1116" y="63" font-size="11" fill="{t['muted']}" text-anchor="end">v3.2 // ID: FARRAS</text>

{specs}

<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur="0.5s" begin="2.50s" fill="freeze"/>
<text x="470" y="525" font-size="13.5" fill="{t['muted']}">&#9656; Tech stack, GitHub stats &amp; project cards below &#8595; <tspan fill="{t['primary']}">&#9608;<animate attributeName="fill-opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></tspan></text>
</g>
</g>
<rect x="3" y="3" width="1174" height="604" rx="17" fill="none" stroke="url(#accent)" stroke-width="3" opacity="0.55" filter="url(#glow8)"/>
<rect x="3" y="3" width="1174" height="604" rx="17" fill="none" stroke="url(#accent)" stroke-width="1.6"/>
</svg>
"""


def main() -> None:
    dither_dark, dither_light = build_dither_paths(PROFILE_PATH)
    outputs = [
        ("dark", "dark.svg", dither_dark),
        ("light", "light.svg", dither_light),
    ]
    for theme_name, filename, dither_d in outputs:
        svg = build_svg(theme_name, dither_d)
        ET.fromstring(svg)
        out_path = os.path.join(BASE_DIR, filename)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"Generated {filename} ({len(svg) // 1024} KB)")


if __name__ == "__main__":
    main()
