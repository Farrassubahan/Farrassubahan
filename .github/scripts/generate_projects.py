#!/usr/bin/env python3
"""
Generate animated, theme-matched project showcase SVGs (projects.svg & projects-light.svg).
Reads merged.json produced by fetch_data.py (or projects.json as fallback) and embeds logos.
"""

import base64
import html
import json
import math
import os
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

THEMES = {
    "dark": {
        "BG": "#0A101F",
        "PANEL": "#0C1426",
        "PANEL_BAR": "#0B1222",
        "CYAN": "#22D3EE",
        "VIOLET": "#A78BFA",
        "VIOLET2": "#7C3AED",
        "EMERALD": "#10B981",
        "TEXT": "#F8FAFC",
        "MUTED": "#94A3B8",
        "DIM": "#475569",
        "STROKE": "rgba(34,211,238,0.28)",
        "STROKE_HI": "rgba(34,211,238,0.50)",
        "STROKE_LO": "rgba(34,211,238,0.22)",
        "BARLINE": "rgba(255,255,255,0.08)",
        "RING_BG": "rgba(148,163,184,0.15)",
        "PILL_BG": "rgba(124,58,237,0.28)",
        "PILL_STROKE": "rgba(167,139,250,0.50)",
        "MONO_TX": "#EDE9FE",
    },
    "light": {
        "BG": "#F8FAFC",
        "PANEL": "#FFFFFF",
        "PANEL_BAR": "#F1F5F9",
        "CYAN": "#0284C7",
        "VIOLET": "#7C3AED",
        "VIOLET2": "#7C3AED",
        "EMERALD": "#059669",
        "TEXT": "#0F172A",
        "MUTED": "#475569",
        "DIM": "#94A3B8",
        "STROKE": "rgba(2,132,199,0.30)",
        "STROKE_HI": "rgba(2,132,199,0.55)",
        "STROKE_LO": "rgba(2,132,199,0.20)",
        "BARLINE": "rgba(0,0,0,0.08)",
        "RING_BG": "rgba(100,116,139,0.20)",
        "PILL_BG": "rgba(124,58,237,0.10)",
        "PILL_STROKE": "rgba(124,58,237,0.35)",
        "MONO_TX": "#FFFFFF",
    },
}

W = 1180
CARD_W = 578
CARD_H = 168
GAP = 14
MARGIN = 5
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def rel_time(iso: str | None) -> str:
    if not iso:
        return "n/a"
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        delta = datetime.now(timezone.utc) - dt
        if delta.days > 365:
            return f"{delta.days // 365}y ago"
        if delta.days > 30:
            return f"{delta.days // 30}mo ago"
        if delta.days > 0:
            return f"{delta.days}d ago"
        hours = delta.seconds // 3600
        return f"{hours}h ago" if hours else "just now"
    except Exception:
        return "n/a"


def load_logo_b64(path: str | None) -> str | None:
    if not path:
        return None
    for base in ("logos", "."):
        full_path = os.path.join(base, path)
        if os.path.exists(full_path):
            ext = os.path.splitext(full_path)[1].lower().lstrip(".")
            mime = {
                "png": "image/png",
                "svg": "image/svg+xml",
                "jpg": "image/jpeg",
                "jpeg": "image/jpeg",
                "webp": "image/webp",
            }.get(ext, "image/png")
            with open(full_path, "rb") as f:
                return f"data:{mime};base64," + base64.b64encode(f.read()).decode("ascii")
    return None


def wrap_text(text: str, max_chars: int = 46, max_lines: int = 2) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    used = 0
    for word in words:
        candidate = (cur + " " + word).strip()
        if len(candidate) <= max_chars:
            cur = candidate
            used += 1
        else:
            if cur:
                lines.append(cur)
            cur = word
            if len(lines) == max_lines:
                break
            used += 1
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if len(lines) == max_lines and used < len(words):
        lines[-1] = lines[-1][: max_chars - 1].rstrip() + "..."
    return lines


def donut_segments(languages: dict, cx: int, cy: int, r: int, begin: float, palette: list[str]) -> tuple[str, list]:
    total = sum(languages.values()) or 1
    entries = sorted(languages.items(), key=lambda kv: -kv[1])[:4]
    other = total - sum(v for _, v in entries)
    if other > 0:
        entries.append(("Other", other))
    circumference = 2 * math.pi * r
    out: list[str] = []
    legend: list[tuple[str, float, str]] = []
    offset = 0.0
    t = begin
    for i, (lang, val) in enumerate(entries):
        frac = val / total
        seg = frac * circumference
        col = palette[i % len(palette)]
        out.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="9" '
            f'stroke-dasharray="{seg:.2f} {circumference - seg:.2f}" stroke-dashoffset="{-offset:.2f}" '
            f'transform="rotate(-90 {cx} {cy})" opacity="0">'
            f'<animate attributeName="opacity" from="0" to="1" dur="0.01s" begin="{t:.2f}s" fill="freeze"/>'
            f'<animate attributeName="stroke-dasharray" from="0 {circumference:.2f}" '
            f'to="{seg:.2f} {circumference - seg:.2f}" dur="0.6s" begin="{t:.2f}s" fill="freeze" '
            f'calcMode="spline" keyTimes="0;1" keySplines="0.3 0 0.2 1"/>'
            f"</circle>"
        )
        legend.append((lang, frac, col))
        offset += seg
        t += 0.18
    return "".join(out), legend


def render_card(project: dict, x: int, y: int, idx: int, th: dict, palette: list[str]) -> str:
    begin = 0.20 + idx * 0.12
    parts: list[str] = []
    a = parts.append

    repo = project.get("repo", "").strip().replace("https://github.com/", "").replace("http://github.com/", "").rstrip("/")
    href = f"https://github.com/{esc(repo)}"
    a(f'<a href="{href}" target="_blank">')
    a(f'<g opacity="0" transform="translate({x},{y})">')
    a(f'<animate attributeName="opacity" from="0" to="1" dur="0.45s" begin="{begin:.2f}s" fill="freeze"/>')

    # Mini terminal shell
    a(
        f'<rect width="{CARD_W}" height="{CARD_H}" rx="12" fill="{th["PANEL"]}" stroke="{th["STROKE"]}">'
        f'<animate attributeName="stroke" values="{th["STROKE_LO"]};{th["STROKE_HI"]};{th["STROKE_LO"]}" '
        f'dur="4.5s" begin="{begin + idx * 0.5:.2f}s" repeatCount="indefinite"/></rect>'
    )
    a(f'<rect width="{CARD_W}" height="30" rx="12" fill="{th["PANEL_BAR"]}"/>')
    a(f'<rect y="18" width="{CARD_W}" height="12" fill="{th["PANEL_BAR"]}"/>')
    a(f'<line x1="0" y1="30" x2="{CARD_W}" y2="30" stroke="{th["BARLINE"]}"/>')
    a(f'<text x="16" y="19" font-size="10" fill="{th["MUTED"]}"><tspan fill="{th["CYAN"]}">&#8226;</tspan> {esc(repo)}</text>')

    # Activity indicator dot
    days = 999
    pushed_at = project.get("pushed_at") or ""
    if pushed_at:
        try:
            dt = datetime.fromisoformat(pushed_at.replace("Z", "+00:00"))
            days = (datetime.now(timezone.utc) - dt).days
        except Exception:
            pass
    if days <= 30:
        a(
            f'<circle cx="{CARD_W - 16}" cy="15" r="3.5" fill="{th["EMERALD"]}">'
            f'<animate attributeName="opacity" values="1;0.25;1" dur="1.8s" repeatCount="indefinite"/></circle>'
        )
    else:
        a(f'<circle cx="{CARD_W - 16}" cy="15" r="3.5" fill="{th["DIM"]}"/>')

    # Logo or fallback monogram
    logo = project.get("_logo_b64")
    float_anim = (
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="0 0; 0 -2.5; 0 0" dur="5s" begin="{begin + idx * 0.4:.2f}s" '
        f'repeatCount="indefinite" calcMode="spline" keyTimes="0;0.5;1" '
        f'keySplines="0.4 0 0.6 1;0.4 0 0.6 1"/>'
    )
    if logo:
        a(f'<g>{float_anim}<image x="16" y="44" width="40" height="40" href="{logo}" preserveAspectRatio="xMidYMid meet"/></g>')
    else:
        initial = esc((project.get("name") or "?")[0].upper())
        a(
            f'<g>{float_anim}<rect x="16" y="44" width="40" height="40" rx="9" fill="{th["VIOLET2"]}" opacity="0.9"/>'
            f'<text x="36" y="71" text-anchor="middle" font-size="20" font-weight="700" fill="{th["MONO_TX"]}">{initial}</text></g>'
        )

    # Title + blinking terminal cursor
    name = esc(project.get("name", "unnamed"))
    a(
        f'<text x="68" y="61" font-size="16.5" font-weight="700" fill="{th["TEXT"]}">{name}'
        f'<tspan fill="{th["CYAN"]}">_<animate attributeName="opacity" values="1;0;1" dur="1.2s" '
        f'begin="{begin + 0.35:.2f}s" repeatCount="indefinite"/></tspan></text>'
    )

    # Description (max 2 lines, bounded left of donut legend)
    for i, line in enumerate(wrap_text(project.get("description", ""), max_chars=46)):
        a(f'<text x="68" y="{80 + i * 16}" font-size="11" fill="{th["MUTED"]}">{esc(line)}</text>')

    # Tech pills
    tx = 68.0
    for tag in (project.get("tags") or [])[:3]:
        tw = len(tag) * 6.5 + 14
        a(f'<rect x="{tx:.0f}" y="118" width="{tw:.0f}" height="17" rx="8.5" fill="{th["PILL_BG"]}" stroke="{th["PILL_STROKE"]}"/>')
        a(f'<text x="{tx + tw / 2:.0f}" y="130" text-anchor="middle" font-size="9.5" fill="{th["VIOLET"]}">{esc(tag)}</text>')
        tx += tw + 7

    # Bottom metadata row
    stars = project.get("stars", 0)
    a(
        f'<text x="68" y="155" font-size="11" fill="{th["MUTED"]}">'
        f'<tspan fill="{th["CYAN"]}">&#9733;</tspan> {stars}'
        f'<tspan fill="{th["DIM"]}" dx="14">updated {rel_time(pushed_at)}</tspan></text>'
    )

    # Language donut chart
    langs = project.get("languages") or {}
    if langs:
        cx, cy, r = CARD_W - 56, CARD_H // 2 + 6, 27
        segs, legend = donut_segments(langs, cx, cy, r, begin + 0.25, palette)
        a(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{th["RING_BG"]}" stroke-width="9"/>')
        a(segs)
        top = legend[0]
        a(f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" font-size="11" font-weight="700" fill="{th["TEXT"]}">{top[1] * 100:.0f}%</text>')
        dot_x = cx - r - 102
        text_x = dot_x + 9
        ly = cy - 22
        for lang, frac, col in legend[:3]:
            lang_label = lang if len(lang) <= 10 else lang[:9] + "."
            a(f'<circle cx="{dot_x}" cy="{ly}" r="3.5" fill="{col}"/>')
            a(f'<text x="{text_x}" y="{ly + 4}" font-size="10" fill="{th["MUTED"]}">{esc(lang_label)} {frac * 100:.0f}%</text>')
            ly += 18

    a("</g>")
    a("</a>")
    return "".join(parts)


def build_svg(projects: list[dict], theme: str) -> str:
    th = THEMES[theme]
    palette = [th["VIOLET"], th["CYAN"], th["EMERALD"], "#6366F1", "#64748B", "#94A3B8"]
    rows = math.ceil(len(projects) / 2)
    height = 56 + rows * (CARD_H + GAP) + MARGIN
    gid = f"acc_{theme}"
    out: list[str] = []
    a = out.append

    a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}" font-family="{FONT}" role="img" aria-label="Featured Projects">')
    a(f'<rect width="{W}" height="{height}" rx="14" fill="{th["BG"]}"/>')
    a(
        f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{th["VIOLET2"]}"><animate attributeName="stop-color" values="{th["VIOLET2"]};{th["CYAN"]};{th["EMERALD"]};{th["VIOLET2"]}" dur="10s" repeatCount="indefinite"/></stop>'
        f'<stop offset="1" stop-color="{th["EMERALD"]}"><animate attributeName="stop-color" values="{th["EMERALD"]};{th["VIOLET2"]};{th["CYAN"]};{th["EMERALD"]}" dur="10s" repeatCount="indefinite"/></stop>'
        f"</linearGradient></defs>"
    )
    a(f'<text x="{MARGIN + 6}" y="19" font-size="11" letter-spacing="2" font-weight="700" fill="{th["CYAN"]}">PROJECTS.LIST</text>')
    a(f'<text x="{MARGIN + 140}" y="19" font-size="10" fill="{th["DIM"]}">./projects.sh --featured ({len(projects)})</text>')
    a(f'<line x1="{MARGIN}" y1="29" x2="{W - MARGIN}" y2="29" stroke="url(#{gid})" stroke-width="1.5" opacity="0.75"/>')

    for i, project in enumerate(projects):
        x = MARGIN + (i % 2) * (CARD_W + GAP + 4)
        y = 42 + (i // 2) * (CARD_H + GAP)
        a(render_card(project, x, y, i, th, palette))

    a("</svg>")
    svg = "".join(out)
    ET.fromstring(svg)
    return svg


def main() -> None:
    src = sys.argv[1] if len(sys.argv) > 1 else "merged.json"
    outdir = sys.argv[2] if len(sys.argv) > 2 else "."
    os.makedirs(outdir, exist_ok=True)
    with open(src, encoding="utf-8") as f:
        projects = json.load(f)
    for project in projects:
        project["_logo_b64"] = load_logo_b64(project.get("logo"))
    for theme, fname in (("dark", "projects.svg"), ("light", "projects-light.svg")):
        svg = build_svg(projects, theme)
        out_path = os.path.join(outdir, fname)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"wrote {out_path}: {theme}, {len(projects)} projects, {len(svg) // 1024}KB")


if __name__ == "__main__":
    main()
