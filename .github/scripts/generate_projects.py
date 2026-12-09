#!/usr/bin/env python3
"""
Generate calm, theme-matched project showcase SVGs (projects.svg & projects-light.svg).
Supports both public GitHub repositories and internal/enterprise projects.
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
        "BG": "#0D1117",
        "PANEL": "#131A22",
        "PANEL_BAR": "#17202A",
        "TEAL": "#6EC1BC",
        "GREEN": "#52B788",
        "STEEL": "#7FA8B8",
        "TEXT": "#E6EDF3",
        "MUTED": "#8B949E",
        "DIM": "#52606D",
        "STROKE": "rgba(110,193,188,0.22)",
        "BARLINE": "rgba(139,148,158,0.14)",
        "RING_BG": "rgba(139,148,158,0.15)",
        "PILL_BG": "rgba(110,193,188,0.12)",
        "PILL_STROKE": "rgba(110,193,188,0.32)",
        "PILL_TX": "#7DD3C8",
        "ROLE_BG": "rgba(82,183,136,0.14)",
        "ROLE_STROKE": "rgba(82,183,136,0.38)",
        "ROLE_TX": "#52B788",
        "MONO_TX": "#E6EDF3",
        "DONUT": ["#6EC1BC", "#52B788", "#7FA8B8", "#94A3B8", "#64748B", "#475569"],
    },
    "light": {
        "BG": "#F6F8FA",
        "PANEL": "#FFFFFF",
        "PANEL_BAR": "#F1F5F8",
        "TEAL": "#2A8A84",
        "GREEN": "#2D8A5E",
        "STEEL": "#4F7D8C",
        "TEXT": "#1F2328",
        "MUTED": "#57606A",
        "DIM": "#8C959F",
        "STROKE": "rgba(42,138,132,0.24)",
        "BARLINE": "rgba(31,35,40,0.08)",
        "RING_BG": "rgba(100,116,139,0.18)",
        "PILL_BG": "rgba(42,138,132,0.09)",
        "PILL_STROKE": "rgba(42,138,132,0.28)",
        "PILL_TX": "#2A8A84",
        "ROLE_BG": "rgba(45,138,94,0.10)",
        "ROLE_STROKE": "rgba(45,138,94,0.32)",
        "ROLE_TX": "#2D8A5E",
        "MONO_TX": "#FFFFFF",
        "DONUT": ["#2A8A84", "#2D8A5E", "#4F7D8C", "#64748B", "#94A3B8", "#CBD5E1"],
    },
}

W = 1180
CARD_W = 576
CARD_H = 168
GAP = 16
MARGIN = 6
SANS_FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO_FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"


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


def wrap_text(text: str, max_chars: int = 44, max_lines: int = 2) -> list[str]:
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
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="8.5" '
            f'stroke-dasharray="{seg:.2f} {circumference - seg:.2f}" stroke-dashoffset="{-offset:.2f}" '
            f'transform="rotate(-90 {cx} {cy})" opacity="0">'
            f'<animate attributeName="opacity" from="0" to="1" dur="0.01s" begin="{t:.2f}s" fill="freeze"/>'
            f'<animate attributeName="stroke-dasharray" from="0 {circumference:.2f}" '
            f'to="{seg:.2f} {circumference - seg:.2f}" dur="0.55s" begin="{t:.2f}s" fill="freeze" '
            f'calcMode="spline" keyTimes="0;1" keySplines="0.3 0 0.2 1"/>'
            f"</circle>"
        )
        legend.append((lang, frac, col))
        offset += seg
        t += 0.14
    return "".join(out), legend


def render_card(project: dict, x: int, y: int, idx: int, th: dict) -> str:
    begin = 0.15 + idx * 0.08
    parts: list[str] = []
    a = parts.append

    repo = project.get("repo", "").strip().replace("https://github.com/", "").replace("http://github.com/", "").rstrip("/")
    is_private = bool(project.get("private"))
    href = project.get("url") or (f"https://github.com/{esc(repo)}" if not is_private else "https://github.com/Farrassubahan")

    a(f'<a href="{esc(href)}" target="_blank">')
    a(f'<g opacity="0" transform="translate({x},{y})">')
    a(f'<animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="{begin:.2f}s" fill="freeze"/>')

    # Clean, calm card container
    a(f'<rect width="{CARD_W}" height="{CARD_H}" rx="12" fill="{th["PANEL"]}" stroke="{th["STROKE"]}" stroke-width="1"/>')
    a(f'<rect width="{CARD_W}" height="30" rx="12" fill="{th["PANEL_BAR"]}"/>')
    a(f'<rect y="18" width="{CARD_W}" height="12" fill="{th["PANEL_BAR"]}"/>')
    a(f'<line x1="0" y1="30" x2="{CARD_W}" y2="30" stroke="{th["BARLINE"]}"/>')
    a(f'<text x="16" y="19" font-family="{MONO_FONT}" font-size="10" fill="{th["MUTED"]}"><tspan fill="{th["TEAL"]}">&#8226;</tspan> {esc(repo)}</text>')

    # Activity indicator dot (active if private active or pushed <= 30d)
    days = 999
    pushed_at = project.get("pushed_at") or ""
    if pushed_at:
        try:
            dt = datetime.fromisoformat(pushed_at.replace("Z", "+00:00"))
            days = (datetime.now(timezone.utc) - dt).days
        except Exception:
            pass
    if is_private or days <= 30:
        a(
            f'<circle cx="{CARD_W - 16}" cy="15" r="3.5" fill="{th["GREEN"]}">'
            f'<animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/></circle>'
        )
    else:
        a(f'<circle cx="{CARD_W - 16}" cy="15" r="3.5" fill="{th["DIM"]}"/>')

    # Logo or fallback monogram
    logo = project.get("_logo_b64")
    if logo:
        a(f'<image x="16" y="44" width="40" height="40" href="{logo}" preserveAspectRatio="xMidYMid meet"/>')
    else:
        initial = esc((project.get("name") or "?")[0].upper())
        a(
            f'<rect x="16" y="44" width="40" height="40" rx="9" fill="{th["TEAL"]}" opacity="0.9"/>'
            f'<text x="36" y="71" text-anchor="middle" font-size="20" font-weight="700" fill="{th["MONO_TX"]}">{initial}</text>'
        )

    # Title
    name = esc(project.get("name", "unnamed"))
    a(f'<text x="68" y="61" font-family="{SANS_FONT}" font-size="16" font-weight="700" fill="{th["TEXT"]}">{name}</text>')

    # Description (max 2 lines, bounded left of donut legend)
    for i, line in enumerate(wrap_text(project.get("description", ""), max_chars=44)):
        a(f'<text x="68" y="{80 + i * 16}" font-family="{SANS_FONT}" font-size="11.5" fill="{th["MUTED"]}">{esc(line)}</text>')

    # Tech pills
    tx = 68.0
    for tag in (project.get("tags") or [])[:3]:
        tw = len(tag) * 6.5 + 16
        is_role_tag = tag.lower() == "maintainer"
        p_bg = th["ROLE_BG"] if is_role_tag else th["PILL_BG"]
        p_st = th["ROLE_STROKE"] if is_role_tag else th["PILL_STROKE"]
        p_tx = th["ROLE_TX"] if is_role_tag else th["PILL_TX"]
        a(f'<rect x="{tx:.0f}" y="118" width="{tw:.0f}" height="18" rx="9" fill="{p_bg}" stroke="{p_st}"/>')
        a(f'<text x="{tx + tw / 2:.0f}" y="130.5" text-anchor="middle" font-family="{MONO_FONT}" font-size="9.5" font-weight="600" fill="{p_tx}">{esc(tag)}</text>')
        tx += tw + 7

    # Bottom metadata row
    status_label = project.get("status_label")
    if status_label:
        a(
            f'<text x="68" y="155" font-family="{MONO_FONT}" font-size="10.5" fill="{th["MUTED"]}">'
            f'<tspan fill="{th["GREEN"]}">&#9670;</tspan> {esc(status_label)}</text>'
        )
    else:
        stars = project.get("stars", 0)
        a(
            f'<text x="68" y="155" font-family="{MONO_FONT}" font-size="10.5" fill="{th["MUTED"]}">'
            f'<tspan fill="{th["TEAL"]}">&#9733;</tspan> {stars}'
            f'<tspan fill="{th["DIM"]}" dx="14">updated {rel_time(pushed_at)}</tspan></text>'
        )

    # Language donut chart
    langs = project.get("languages") or {}
    if langs:
        cx, cy, r = CARD_W - 56, CARD_H // 2 + 6, 26
        segs, legend = donut_segments(langs, cx, cy, r, begin + 0.2, th["DONUT"])
        a(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{th["RING_BG"]}" stroke-width="8.5"/>')
        a(segs)
        top = legend[0]
        a(f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" font-family="{MONO_FONT}" font-size="10.5" font-weight="700" fill="{th["TEXT"]}">{top[1] * 100:.0f}%</text>')
        dot_x = cx - r - 104
        text_x = dot_x + 9
        ly = cy - 22
        for lang, frac, col in legend[:3]:
            lang_label = lang if len(lang) <= 10 else lang[:9] + "."
            a(f'<circle cx="{dot_x}" cy="{ly}" r="3.5" fill="{col}"/>')
            a(f'<text x="{text_x}" y="{ly + 4}" font-family="{MONO_FONT}" font-size="10" fill="{th["MUTED"]}">{esc(lang_label)} {frac * 100:.0f}%</text>')
            ly += 18

    a("</g>")
    a("</a>")
    return "".join(parts)


def build_svg(projects: list[dict], theme: str) -> str:
    th = THEMES[theme]
    rows = math.ceil(len(projects) / 2)
    height = 54 + rows * (CARD_H + GAP) + MARGIN
    gid = f"acc_{theme}"
    out: list[str] = []
    a = out.append

    a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}" role="img" aria-label="Featured Projects">')
    a(f'<rect width="{W}" height="{height}" rx="14" fill="{th["BG"]}"/>')
    a(
        f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{th["TEAL"]}"/>'
        f'<stop offset="100%" stop-color="{th["GREEN"]}"/>'
        f"</linearGradient></defs>"
    )
    a(f'<text x="{MARGIN + 6}" y="20" font-family="{MONO_FONT}" font-size="11" letter-spacing="2" font-weight="700" fill="{th["TEAL"]}">PROJECTS.LIST</text>')
    a(f'<text x="{MARGIN + 140}" y="20" font-family="{MONO_FONT}" font-size="10.5" fill="{th["DIM"]}">Selected &amp; maintained systems ({len(projects)})</text>')
    a(f'<line x1="{MARGIN}" y1="31" x2="{W - MARGIN}" y2="31" stroke="url(#{gid})" stroke-width="1.5" opacity="0.7"/>')

    for i, project in enumerate(projects):
        x = MARGIN + (i % 2) * (CARD_W + GAP)
        y = 44 + (i // 2) * (CARD_H + GAP)
        a(render_card(project, x, y, i, th))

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
