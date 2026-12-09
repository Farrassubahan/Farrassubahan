#!/usr/bin/env python3
"""Post-process Platane/snk SVGs to give the snake a smooth aurora/prism multi-color flow."""

import re
import sys

PALETTES = {
    "dark": (
        ("0%", "#22D3EE"),
        ("20%", "#34D399"),
        ("40%", "#FACC15"),
        ("60%", "#FB7185"),
        ("80%", "#60A5FA"),
        ("100%", "#22D3EE"),
    ),
    "light": (
        ("0%", "#0891B2"),
        ("20%", "#059669"),
        ("40%", "#D97706"),
        ("60%", "#E11D48"),
        ("80%", "#2563EB"),
        ("100%", "#0891B2"),
    ),
}


def style_svg(svg: str, mode: str) -> str:
    stops = PALETTES[mode]
    kf_body = "".join(f"{pct}{{fill:{col}}}" for pct, col in stops)
    aurora_kf = f"@keyframes aurora{{{kf_body}}}"

    svg = svg.replace("</style>", f"{aurora_kf}</style>", 1)

    dur_match = re.search(r"\.s\{[^}]*animation:none linear (\d+ms)", svg)
    cycle_dur = dur_match.group(1) if dur_match else "46100ms"

    for idx in range(16):
        pattern = rf"(\.s\.s{idx}\{{[^}}]*?)animation-name:s{idx}(\}})"
        if not re.search(pattern, svg):
            continue
        delay = -idx * 1100
        replacement = (
            rf"\1animation-name:s{idx},aurora;"
            rf"animation-duration:{cycle_dur},5500ms;"
            rf"animation-timing-function:linear,linear;"
            rf"animation-iteration-count:infinite,infinite;"
            rf"animation-delay:0ms,{delay}ms\2"
        )
        svg = re.sub(pattern, replacement, svg, count=1)

    return svg


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit("Usage: style_snake.py <svg_path> <dark|light>")
    path, mode = sys.argv[1], sys.argv[2]
    with open(path, encoding="utf-8") as f:
        svg = f.read()
    styled = style_svg(svg, mode)
    with open(path, "w", encoding="utf-8") as f:
        f.write(styled)
    print(f"Styled {path} ({mode})")


if __name__ == "__main__":
    main()
