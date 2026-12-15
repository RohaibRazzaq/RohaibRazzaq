"""Shared dual-theme Tokyo Night palettes, vector glyphs, and safe SVG helpers."""

from __future__ import annotations

from html import escape

PALETTES: dict[str, dict[str, str]] = {
    "dark": {
        "bg0": "#1a1b26",
        "bg1": "#16161e",
        "bg2": "#1f2335",
        "surface": "#24283b",
        "border": "#292e42",
        "pill_bg": "#24283b",
        "pill_stroke": "#3b4261",
        "track": "#292e42",
        "primary": "#7aa2f7",
        "secondary": "#7dcfff",
        "tertiary": "#bb9af7",
        "pink": "#f7768e",
        "green": "#9ece6a",
        "amber": "#e0af68",
        "text": "#c0caf5",
        "subtext": "#a9b1d6",
        "muted": "#8c96bd",
        "grid": "#c0caf5",
        "grid_opacity": "0.035",
        "node_fill": "#1a1b26",
        "glow_primary_op": "0.16",
        "glow_secondary_op": "0.12",
        "badge_bg_op": "0.13",
        "badge_stroke_op": "0.34",
        "arrow_op": "0.9",
    },
    "light": {
        "bg0": "#f5f6fa",
        "bg1": "#eef0f6",
        "bg2": "#e9ebf2",
        "surface": "#ffffff",
        "border": "#cfd4e3",
        "pill_bg": "#e4e7f2",
        "pill_stroke": "#c0c7dc",
        "track": "#dde1ee",
        "primary": "#2e7de9",
        "secondary": "#007197",
        "tertiary": "#7847bd",
        "pink": "#d20065",
        "green": "#387068",
        "amber": "#8c6c3e",
        "text": "#1f2335",
        "subtext": "#3b4261",
        "muted": "#565f89",
        "grid": "#1f2335",
        "grid_opacity": "0.04",
        "node_fill": "#f5f6fa",
        "glow_primary_op": "0.10",
        "glow_secondary_op": "0.08",
        "badge_bg_op": "0.10",
        "badge_stroke_op": "0.30",
        "arrow_op": "0.9",
    },
}

LANG_COLORS: dict[str, dict[str, str]] = {
    "dark": {
        "Python": "#7aa2f7",
        "Go": "#7dcfff",
        "TypeScript": "#bb9af7",
        "JavaScript": "#e0af68",
        "HTML": "#f7768e",
        "CSS": "#c099ff",
        "Dart": "#2ac3de",
        "Dockerfile": "#73daca",
        "PLpgSQL": "#9ece6a",
        "C++": "#ff9e64",
        "Shell": "#9ece6a",
        "Mako": "#ff9e64",
        "Other": "#8c96bd",
    },
    "light": {
        "Python": "#2e7de9",
        "Go": "#007197",
        "TypeScript": "#7847bd",
        "JavaScript": "#8c6c3e",
        "HTML": "#d20065",
        "CSS": "#9854f1",
        "Dart": "#006a83",
        "Dockerfile": "#387068",
        "PLpgSQL": "#587539",
        "C++": "#b15c00",
        "Shell": "#587539",
        "Mako": "#b15c00",
        "Other": "#565f89",
    },
}


def xml_text(value: str) -> str:
    """Escape text safely for SVG XML attributes and text nodes."""
    return escape(value, quote=True)


def render_pills(
    pills: list[str],
    theme: dict[str, str],
    *,
    start_x: float = 20.0,
    y: float = 148.0,
    gap: float = 6.0,
    max_right: float = 372.0,
) -> str:
    """Render monospace tech pills inside a bounded card width without clipping."""
    lines: list[str] = []
    cur_x = start_x
    for label in pills:
        width = round(max(36.0, len(label) * 5.8 + 16.0), 1)
        if cur_x + width > max_right:
            raise ValueError(
                f"Pill {label!r} ends at {cur_x + width:.1f}px, exceeding max_right={max_right}"
            )
        cx = cur_x + width / 2.0
        lines.append(
            f'    <rect x="{cur_x:.1f}" y="{y:.0f}" width="{width:.1f}" height="21" rx="6" '
            f'fill="{theme["pill_bg"]}" stroke="{theme["pill_stroke"]}" stroke-width="1"/>'
            f'<text x="{cx:.1f}" y="{y + 14:.0f}" text-anchor="middle" class="mono" '
            f'font-size="9.6" font-weight="500" fill="{theme["text"]}">{xml_text(label)}</text>'
        )
        cur_x += width + gap
    return "\n".join(lines)


def render_lock_glyph(
    x: float,
    y: float,
    color: str,
    *,
    scale: float = 1.0,
    opacity: float = 1.0,
    show_keyhole: bool = False,
) -> str:
    """Render a clean vector padlock SVG group."""
    keyhole = f'<circle cx="5.2" cy="8.1" r="0.85" fill="{color}"/>' if show_keyhole else ""
    op_attr = f' opacity="{opacity:.2f}"' if opacity < 1.0 else ""
    tf = (
        f"translate({x:.1f}, {y:.1f}) scale({scale:.2f})"
        if abs(scale - 1.0) > 1e-6
        else f"translate({x:.1f}, {y:.1f})"
    )
    return (
        f'    <g transform="{tf}"{op_attr}>\n'
        f'      <path d="M2.6 4.7V3.4a2.6 2.6 0 1 1 5.2 0v1.3" stroke="{color}" stroke-width="1.25" stroke-linecap="round"/>\n'
        f'      <rect x="1.2" y="4.7" width="8.0" height="6.2" rx="1.5" stroke="{color}" stroke-width="1.25"/>\n'
        f"      {keyhole}\n"
        f"    </g>"
    )


def render_star_glyph(x: float, y: float, color: str) -> str:
    """Render a crisp 10x10 SVG 5-point star glyph for OSS star badges."""
    return (
        f'    <g transform="translate({x:.1f}, {y:.1f})">\n'
        f'      <polygon points="5,0.6 6.4,3.4 9.5,3.8 7.2,6 7.8,9.1 5,7.6 2.2,9.1 2.8,6 0.5,3.8 3.6,3.4" '
        f'fill="{color}" fill-opacity="0.22" stroke="{color}" stroke-width="1.15" stroke-linejoin="round"/>\n'
        f"    </g>"
    )


def render_arrow_glyph(x: float, y: float, color: str, opacity: str = "0.9") -> str:
    """Render a crisp vector diagonal northeast arrow (no text/font dependency)."""
    return (
        f'    <g transform="translate({x:.1f}, {y:.1f})" opacity="{opacity}">\n'
        f'      <path d="M1.5 8.5L8.5 1.5M3.5 1.5h5v5" stroke="{color}" stroke-width="1.55" '
        f'stroke-linecap="round" stroke-linejoin="round"/>\n'
        f"    </g>"
    )
