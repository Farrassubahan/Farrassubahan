#!/usr/bin/env python3
"""Generate clean, theme-aware daily tech stack panels (stack.svg and stack-light.svg)."""

import html
import os
import xml.etree.ElementTree as ET

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SANS_FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO_FONT = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "dark": {
        "bg": "#0D1117",
        "card": "#131A22",
        "card_bar": "#17202A",
        "border": "rgba(110,193,188,0.22)",
        "barline": "rgba(139,148,158,0.14)",
        "pill": "#17202A",
        "pill_border": "rgba(139,148,158,0.20)",
        "ag_pill": "rgba(110,193,188,0.12)",
        "ag_border": "rgba(110,193,188,0.45)",
        "teal": "#6EC1BC",
        "green": "#52B788",
        "text": "#E6EDF3",
        "muted": "#8B949E",
        "dim": "#52606D",
    },
    "light": {
        "bg": "#F6F8FA",
        "card": "#FFFFFF",
        "card_bar": "#F1F5F8",
        "border": "rgba(42,138,132,0.24)",
        "barline": "rgba(31,35,40,0.08)",
        "pill": "#F6F8FA",
        "pill_border": "rgba(31,35,40,0.12)",
        "ag_pill": "rgba(42,138,132,0.10)",
        "ag_border": "rgba(42,138,132,0.42)",
        "teal": "#2A8A84",
        "green": "#2D8A5E",
        "text": "#1F2328",
        "muted": "#57606A",
        "dim": "#8C959F",
    },
}

# Crisp geometric 18x18 brand/tech icons (pure SVG primitives, zero external dependencies)
def icon_laravel() -> str:
    return '<path d="M3 4l4 2v7l5 3v-5l4-2v4l-4 2.3-7-4V5.2L3 4z" fill="none" stroke="#EF4444" stroke-width="1.8" stroke-linejoin="round"/><path d="M7 6l5-2.5L16 5.5 11 8z" fill="#EF4444" fill-opacity="0.35" stroke="#EF4444" stroke-width="1.4" stroke-linejoin="round"/>'

def icon_php() -> str:
    return '<ellipse cx="9" cy="9" rx="8" ry="5" fill="#4F5B93"/><text x="9" y="11.5" text-anchor="middle" font-size="6.5" font-weight="800" fill="#FFFFFF" font-family="sans-serif">php</text>'

def icon_go() -> str:
    return '<rect x="1" y="3" width="16" height="12" rx="4" fill="#00ADD8" fill-opacity="0.2" stroke="#00ADD8" stroke-width="1.5"/><text x="9" y="11.5" text-anchor="middle" font-size="7.5" font-weight="800" fill="#00ADD8" font-family="sans-serif">GO</text>'

def icon_python() -> str:
    return '<path d="M9 2C6 2 5.5 3.5 5.5 5v1.5h4v1H4.5C3 7.5 2 8.7 2 10.5s1 3 2.5 3H6v-1.8c0-1.4 1.1-2.5 2.5-2.5h3c1.1 0 2-.9 2-2V5c0-1.6-1.2-3-4.5-3z" fill="#38BDF8"/><path d="M9 16c3 0 3.5-1.5 3.5-3v-1.5h-4v-1h5c1.5 0 2.5-1.2 2.5-3s-1-3-2.5-3H12v1.8c0 1.4-1.1 2.5-2.5 2.5h-3c-1.1 0-2 .9-2 2V13c0 1.6 1.2 3 4.5 3z" fill="#EAB308"/>'

def icon_blade() -> str:
    return '<path d="M4 14L14 4M9 3l6 6M4 9l5 5" stroke="#FB7185" stroke-width="1.8" stroke-linecap="round"/>'

def icon_api() -> str:
    return '<circle cx="4" cy="9" r="2" fill="#6EC1BC"/><circle cx="14" cy="5" r="2" fill="#52B788"/><circle cx="14" cy="13" r="2" fill="#6EC1BC"/><path d="M6 8.5l6-3M6 9.5l6 3" stroke="#6EC1BC" stroke-width="1.5"/>'

def icon_composer() -> str:
    return '<path d="M4 5h10v8a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V5z" fill="#A16207" fill-opacity="0.25" stroke="#D97706" stroke-width="1.6"/><path d="M7 5V3h4v2" stroke="#D97706" stroke-width="1.6"/>'

def icon_jwt() -> str:
    return '<path d="M9 2v14M3 5.5l12 7M15 5.5l-12 7" stroke="#52B788" stroke-width="1.8" stroke-linecap="round"/>'

def icon_js() -> str:
    return '<rect x="1" y="1" width="16" height="16" rx="3" fill="#F7DF1E"/><text x="14.5" y="14.5" text-anchor="end" font-size="9" font-weight="900" fill="#111827" font-family="sans-serif">JS</text>'

def icon_ts() -> str:
    return '<rect x="1" y="1" width="16" height="16" rx="3" fill="#3178C6"/><text x="14.5" y="14.5" text-anchor="end" font-size="9" font-weight="900" fill="#FFFFFF" font-family="sans-serif">TS</text>'

def icon_react() -> str:
    return '<circle cx="9" cy="9" r="1.8" fill="#38BDF8"/><ellipse cx="9" cy="9" rx="7" ry="2.8" fill="none" stroke="#38BDF8" stroke-width="1.2"/><ellipse cx="9" cy="9" rx="7" ry="2.8" fill="none" stroke="#38BDF8" stroke-width="1.2" transform="rotate(60 9 9)"/><ellipse cx="9" cy="9" rx="7" ry="2.8" fill="none" stroke="#38BDF8" stroke-width="1.2" transform="rotate(120 9 9)"/>'

def icon_mobile() -> str:
    return '<rect x="4" y="1.5" width="10" height="15" rx="2" fill="none" stroke="#52B788" stroke-width="1.6"/><line x1="7.5" y1="13.5" x2="10.5" y2="13.5" stroke="#52B788" stroke-width="1.5" stroke-linecap="round"/>'

def icon_tailwind() -> str:
    return '<path d="M3 7.5c1.5-2.5 3.5-2.5 5-1 1 .9 2 1.2 3.2.4.8-.5 1.4-1.3 1.8-2.4-1.5 2.5-3.5 2.5-5 1-1-.9-2-1.2-3.2-.4-.8.5-1.4 1.3-1.8 2.4zm0 5c1.5-2.5 3.5-2.5 5-1 1 .9 2 1.2 3.2.4.8-.5 1.4-1.3 1.8-2.4-1.5 2.5-3.5 2.5-5 1-1-.9-2-1.2-3.2-.4-.8.5-1.4 1.3-1.8 2.4z" fill="#38BDF8"/>'

def icon_bootstrap() -> str:
    return '<rect x="1.5" y="2" width="15" height="14" rx="3.5" fill="#6EC1BC" fill-opacity="0.22" stroke="#6EC1BC" stroke-width="1.5"/><text x="9" y="12.5" text-anchor="middle" font-size="10" font-weight="800" fill="#6EC1BC" font-family="sans-serif">B</text>'

def icon_web() -> str:
    return '<path d="M3 4h12l-1.2 9.5L9 15.5l-4.8-2L3 4z" fill="none" stroke="#F97316" stroke-width="1.6" stroke-linejoin="round"/>'

def icon_vite() -> str:
    return '<polygon points="2,3 16,3 9,16" fill="#52B788" fill-opacity="0.25" stroke="#52B788" stroke-width="1.5" stroke-linejoin="round"/>'

def icon_postgres() -> str:
    return '<ellipse cx="9" cy="4.5" rx="6" ry="2.2" fill="none" stroke="#38BDF8" stroke-width="1.5"/><path d="M3 4.5v9c0 1.2 2.7 2.2 6 2.2s6-1 6-2.2v-9" fill="none" stroke="#38BDF8" stroke-width="1.5"/><path d="M3 9c0 1.2 2.7 2.2 6 2.2s6-1 6-2.2" fill="none" stroke="#38BDF8" stroke-width="1.5"/>'

def icon_mysql() -> str:
    return '<ellipse cx="9" cy="4.5" rx="6" ry="2.2" fill="none" stroke="#52B788" stroke-width="1.5"/><path d="M3 4.5v9c0 1.2 2.7 2.2 6 2.2s6-1 6-2.2v-9" fill="none" stroke="#52B788" stroke-width="1.5"/><path d="M3 9c0 1.2 2.7 2.2 6 2.2s6-1 6-2.2" fill="none" stroke="#52B788" stroke-width="1.5"/>'

def icon_git() -> str:
    return '<circle cx="5" cy="4.5" r="1.8" fill="#F97316"/><circle cx="5" cy="13.5" r="1.8" fill="#F97316"/><circle cx="13" cy="6.5" r="1.8" fill="#F97316"/><path d="M5 6.3v5.4M5 11.5c3 0 8-1 8-3.2" fill="none" stroke="#F97316" stroke-width="1.6"/>'

def icon_laragon() -> str:
    return '<polygon points="9,2 15.5,5.5 15.5,12.5 9,16 2.5,12.5 2.5,5.5" fill="#0EA5E9" fill-opacity="0.2" stroke="#0EA5E9" stroke-width="1.5" stroke-linejoin="round"/><path d="M9 2v14M2.5 5.5L9 9l6.5-3.5" stroke="#0EA5E9" stroke-width="1.3"/>'

def icon_vscode() -> str:
    return '<path d="M13 2.5l3 1.5v10l-3 1.5-8.5-7 8.5-6zM3.5 6l2.5 3-2.5 3" fill="none" stroke="#38BDF8" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/>'

def icon_postman() -> str:
    return '<circle cx="9" cy="9" r="6.5" fill="#FF6C37" fill-opacity="0.2" stroke="#FF6C37" stroke-width="1.5"/><path d="M6.5 11.5l5-5m0 0H8m3.5 0v3.5" fill="none" stroke="#FF6C37" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'

def icon_antigravity(t: dict) -> str:
    return (
        f'<path d="M9 2L3.5 15.5l2.4-.9L9 7.2l3.1 7.4 2.4.9L9 2z" fill="{t["teal"]}"/>'
        f'<path d="M5.2 12.2c2.2-1.8 5.4-1.8 7.6 0" fill="none" stroke="{t["green"]}" stroke-width="1.8" stroke-linecap="round"/>'
        f'<circle cx="15" cy="4" r="1.5" fill="{t["green"]}"/>'
    )


def render_pill(x: int, y: int, w: int, icon_svg: str, label: str, t: dict, highlight: bool = False) -> str:
    bg = t["ag_pill"] if highlight else t["pill"]
    bd = t["ag_border"] if highlight else t["pill_border"]
    fw = "700" if highlight else "600"
    tx_col = t["teal"] if highlight else t["text"]
    return (
        f'<g transform="translate({x},{y})">'
        f'<rect width="{w}" height="34" rx="8" fill="{bg}" stroke="{bd}" stroke-width="1"/>'
        f'<g transform="translate(10,8)">{icon_svg}</g>'
        f'<text x="34" y="21.5" font-family="{SANS_FONT}" font-size="12" font-weight="{fw}" fill="{tx_col}">{html.escape(label)}</text>'
        f"</g>"
    )


def render_card(x: int, y: int, w: int, h: int, title: str, subtitle: str, header_icon: str, pills_svg: str, t: dict) -> str:
    return (
        f'<g transform="translate({x},{y})">'
        f'<rect width="{w}" height="{h}" rx="12" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>'
        f'<rect width="{w}" height="38" rx="12" fill="{t["card_bar"]}"/>'
        f'<rect y="24" width="{w}" height="14" fill="{t["card_bar"]}"/>'
        f'<line x1="0" y1="38" x2="{w}" y2="38" stroke="{t["barline"]}" stroke-width="1"/>'
        f'<g transform="translate(14,10)">{header_icon}</g>'
        f'<text x="38" y="23.5" font-family="{SANS_FONT}" font-size="13" font-weight="700" fill="{t["text"]}">{html.escape(title)}</text>'
        f'<text x="{w - 14}" y="23" text-anchor="end" font-family="{MONO_FONT}" font-size="10" fill="{t["dim"]}">{html.escape(subtitle)}</text>'
        f"{pills_svg}"
        f"</g>"
    )


def build_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 1180, 290
    card_w, card_h = 376, 232
    gap = 20
    margin = 6

    hdr_backend = f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="{t["teal"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="8" rx="2"/><rect x="2" y="13" width="20" height="8" rx="2"/><line x1="6" y1="7" x2="6.01" y2="7"/><line x1="6" y1="17" x2="6.01" y2="17"/></svg>'
    hdr_frontend = f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="{t["green"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>'
    hdr_tools = f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="{t["teal"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>'

    backend_items = [
        (icon_laravel(), "Laravel"), (icon_php(), "PHP"),
        (icon_go(), "Go"), (icon_python(), "Python"),
        (icon_blade(), "Blade"), (icon_api(), "REST API"),
        (icon_composer(), "Composer"), (icon_jwt(), "JWT Auth"),
    ]
    frontend_items = [
        (icon_js(), "JavaScript"), (icon_ts(), "TypeScript"),
        (icon_react(), "React"), (icon_mobile(), "React Native"),
        (icon_tailwind(), "Tailwind CSS"), (icon_bootstrap(), "Bootstrap"),
        (icon_web(), "HTML5 & CSS3"), (icon_vite(), "Vite & Expo"),
    ]
    tools_items = [
        (icon_postgres(), "PostgreSQL"), (icon_mysql(), "MySQL"),
        (icon_git(), "Git & GitHub"), (icon_laragon(), "Laragon"),
        (icon_vscode(), "VS Code"), (icon_postman(), "Postman"),
    ]

    def grid_pills(items: list[tuple[str, str]]) -> str:
        out = []
        for idx, (ico, lbl) in enumerate(items):
            px = 14 + (idx % 2) * 178
            py = 52 + (idx // 2) * 43
            out.append(render_pill(px, py, 170, ico, lbl, t))
        return "".join(out)

    tools_pills = grid_pills(tools_items) + render_pill(
        14, 52 + 3 * 43, 348, icon_antigravity(t), "Antigravity — AI Coding Partner", t, highlight=True
    )

    cards = "\n".join([
        render_card(margin, 44, card_w, card_h, "Backend & Core", "server", hdr_backend, grid_pills(backend_items), t),
        render_card(margin + card_w + gap, 44, card_w, card_h, "Frontend & Mobile", "client", hdr_frontend, grid_pills(frontend_items), t),
        render_card(margin + 2 * (card_w + gap), 44, card_w, card_h, "Databases & Daily Tools", "workflow", hdr_tools, tools_pills, t),
    ])

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Daily Tech Stack and Tools">
<rect width="{w}" height="{h}" rx="14" fill="{t['bg']}"/>
<defs>
  <linearGradient id="stack_acc_{theme_name}" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{t['teal']}"/>
    <stop offset="100%" stop-color="{t['green']}"/>
  </linearGradient>
</defs>
<text x="{margin + 6}" y="20" font-family="{MONO_FONT}" font-size="11" letter-spacing="2" font-weight="700" fill="{t['teal']}">DAILY.STACK</text>
<text x="{margin + 124}" y="20" font-family="{MONO_FONT}" font-size="10.5" fill="{t['dim']}">Languages, frameworks &amp; daily tools</text>
<line x1="{margin}" y1="31" x2="{w - margin}" y2="31" stroke="url(#stack_acc_{theme_name})" stroke-width="1.5" opacity="0.7"/>
{cards}
</svg>
"""
    ET.fromstring(svg)
    return svg


def main() -> None:
    for theme_name, fname in (("dark", "stack.svg"), ("light", "stack-light.svg")):
        svg = build_svg(theme_name)
        with open(os.path.join(BASE_DIR, fname), "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"Generated {fname} ({len(svg) // 1024} KB)")


if __name__ == "__main__":
    main()
