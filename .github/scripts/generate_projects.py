#!/usr/bin/env python3
"""
Generate theme-matched project showcase SVGs (projects.svg & projects-light.svg)
with authentic per-language donut colors and multi-color tech tag pills.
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
        "TEAL": "#38BDF8",
        "GREEN": "#34D399",
        "GOLD": "#FBBF24",
        "CORAL": "#FB7185",
        "TEXT": "#E6EDF3",
        "MUTED": "#8B949E",
        "DIM": "#52606D",
        "STROKE": "rgba(148,163,184,0.22)",
        "BARLINE": "rgba(139,148,158,0.14)",
        "RING_BG": "rgba(139,148,158,0.15)",
        "MONO_TX": "#E6EDF3",
        "LANG": {
            "PHP": "#818CF8",
            "Blade": "#FB7185",
            "JavaScript": "#FACC15",
            "TypeScript": "#38BDF8",
            "Go": "#22D3EE",
            "Python": "#34D399",
            "HTML": "#FB923C",
            "CSS": "#F472B6",
            "PowerShell": "#60A5FA",
            "Shell": "#A3E635",
            "Dockerfile": "#38BDF8",
            "GDScript": "#38BDF8",
            "GDShader": "#A78BFA",
            "Batchfile": "#FBBF24",
            "Other": "#94A3B8",
        },
        "FALLBACK": ["#38BDF8", "#34D399", "#FACC15", "#FB7185", "#818CF8", "#FB923C"],
        "TAG_ALPHA_BG": "0.14",
        "TAG_ALPHA_ST": "0.38",
    },
    "light": {
        "BG": "#F6F8FA",
        "PANEL": "#FFFFFF",
        "PANEL_BAR": "#F1F5F8",
        "TEAL": "#0284C7",
        "GREEN": "#059669",
        "GOLD": "#D97706",
        "CORAL": "#E11D48",
        "TEXT": "#1F2328",
        "MUTED": "#57606A",
        "DIM": "#8C959F",
        "STROKE": "rgba(31,35,40,0.14)",
        "BARLINE": "rgba(31,35,40,0.08)",
        "RING_BG": "rgba(100,116,139,0.18)",
        "MONO_TX": "#FFFFFF",
        "LANG": {
            "PHP": "#4F46E5",
            "Blade": "#E11D48",
            "JavaScript": "#CA8A04",
            "TypeScript": "#0284C7",
            "Go": "#0891B2",
            "Python": "#059669",
            "HTML": "#EA580C",
            "CSS": "#DB2777",
            "PowerShell": "#2563EB",
            "Shell": "#65A30D",
            "Dockerfile": "#0284C7",
            "GDScript": "#0284C7",
            "GDShader": "#7C3AED",
            "Batchfile": "#D97706",
            "Other": "#64748B",
        },
        "FALLBACK": ["#0284C7", "#059669", "#CA8A04", "#E11D48", "#4F46E5", "#EA580C"],
        "TAG_ALPHA_BG": "0.10",
        "TAG_ALPHA_ST": "0.34",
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


def hex_to_rgba(hex_col: str, alpha: str) -> str:
    h = hex_col.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


def lang_color(lang: str, idx: int, th: dict) -> str:
    return th["LANG"].get(lang) or th["FALLBACK"][idx % len(th["FALLBACK"])]


def tag_color(tag: str, th: dict) -> str:
    low = tag.lower()
    lang = th["LANG"]
    if any(k in low for k in ("zero-trust", "security", "tunnel")):
        return th["GREEN"]
    if any(k in low for k in ("cloudflare", "grafana", "prometheus")):
        return lang["HTML"]
    if any(k in low for k in ("godot", "docker", "nginx", "container")):
        return th["TEAL"]
    if any(k in low for k in ("gdscript", "php", "jwt", "cli")):
        return lang["PHP"]
    if any(k in low for k in ("gdshader", "shader")):
        return th["GOLD"]
    if any(k in low for k in ("laravel", "blade")):
        return lang["Blade"]
    if any(k in low for k in ("javascript", "canvas", "vite")):
        return lang["JavaScript"]
    if any(k in low for k in ("react", "typescript", "tailwind", "expo")):
        return lang["TypeScript"]
    if any(k in low for k in ("go", "cloud", "rest", "curl")):
        return lang["Go"]
    if any(k in low for k in ("python", "tkinter", "pyautogui", "postgres", "mysql", "maintainer")):
        return lang["Python"]
    if any(k in low for k in ("html", "midtrans", "bootstrap")):
        return lang["HTML"]
    if any(k in low for k in ("css", "shadcn")):
        return lang["CSS"]
    return th["TEAL"]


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


def donut_segments(languages: dict, cx: int, cy: int, r: int, begin: float, th: dict) -> tuple[str, list]:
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
        col = lang_color(lang, i, th)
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

    langs = project.get("languages") or {}
    top_lang = max(langs.items(), key=lambda kv: kv[1])[0] if langs else ""
    accent_col = lang_color(top_lang, idx, th) if top_lang else th["TEAL"]

    a(f'<a href="{esc(href)}" target="_blank">')
    a(f'<g opacity="0" transform="translate({x},{y})">')
    a(f'<animate attributeName="opacity" from="0" to="1" dur="0.4s" begin="{begin:.2f}s" fill="freeze"/>')

    # Card shell with subtle top language accent bar
    a(f'<rect width="{CARD_W}" height="{CARD_H}" rx="12" fill="{th["PANEL"]}" stroke="{th["STROKE"]}" stroke-width="1"/>')
    a(f'<rect width="{CARD_W}" height="30" rx="12" fill="{th["PANEL_BAR"]}"/>')
    a(f'<rect y="18" width="{CARD_W}" height="12" fill="{th["PANEL_BAR"]}"/>')
    a(f'<line x1="0" y1="30" x2="{CARD_W}" y2="30" stroke="{th["BARLINE"]}"/>')
    a(f'<text x="16" y="19" font-family="{MONO_FONT}" font-size="10" fill="{th["MUTED"]}"><tspan fill="{accent_col}">&#8226;</tspan> {esc(repo)}</text>')

    # Activity indicator dot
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
            f'<rect x="16" y="44" width="40" height="40" rx="9" fill="{accent_col}" opacity="0.9"/>'
            f'<text x="36" y="71" text-anchor="middle" font-size="20" font-weight="700" fill="{th["MONO_TX"]}">{initial}</text>'
        )

    # Title
    name = esc(project.get("name", "unnamed"))
    a(f'<text x="68" y="61" font-family="{SANS_FONT}" font-size="16" font-weight="700" fill="{th["TEXT"]}">{name}</text>')

    # Description
    for i, line in enumerate(wrap_text(project.get("description", ""), max_chars=44)):
        a(f'<text x="68" y="{80 + i * 16}" font-family="{SANS_FONT}" font-size="11.5" fill="{th["MUTED"]}">{esc(line)}</text>')

    # Multi-color semantic tech pills
    tx = 68.0
    for tag in (project.get("tags") or [])[:3]:
        tw = len(tag) * 6.5 + 16
        t_col = tag_color(tag, th)
        p_bg = hex_to_rgba(t_col, th["TAG_ALPHA_BG"])
        p_st = hex_to_rgba(t_col, th["TAG_ALPHA_ST"])
        a(f'<rect x="{tx:.0f}" y="118" width="{tw:.0f}" height="18" rx="9" fill="{p_bg}" stroke="{p_st}"/>')
        a(f'<text x="{tx + tw / 2:.0f}" y="130.5" text-anchor="middle" font-family="{MONO_FONT}" font-size="9.5" font-weight="600" fill="{t_col}">{esc(tag)}</text>')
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
            f'<tspan fill="{th["GOLD"]}">&#9733;</tspan> {stars}'
            f'<tspan fill="{th["DIM"]}" dx="14">updated {rel_time(pushed_at)}</tspan></text>'
        )

    # Language donut chart
    if langs:
        cx, cy, r = CARD_W - 56, CARD_H // 2 + 6, 26
        segs, legend = donut_segments(langs, cx, cy, r, begin + 0.2, th)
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
        f'<stop offset="35%" stop-color="{th["GREEN"]}"/>'
        f'<stop offset="70%" stop-color="{th["GOLD"]}"/>'
        f'<stop offset="100%" stop-color="{th["CORAL"]}"/>'
        f"</linearGradient></defs>"
    )
    a(f'<text x="{MARGIN + 6}" y="20" font-family="{MONO_FONT}" font-size="11" letter-spacing="2" font-weight="700" fill="{th["TEAL"]}">PROJECTS.LIST</text>')
    a(f'<text x="{MARGIN + 140}" y="20" font-family="{MONO_FONT}" font-size="10.5" fill="{th["DIM"]}">Selected &amp; maintained systems ({len(projects)})</text>')
    a(f'<line x1="{MARGIN}" y1="31" x2="{W - MARGIN}" y2="31" stroke="url(#{gid})" stroke-width="1.5" opacity="0.8"/>')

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
