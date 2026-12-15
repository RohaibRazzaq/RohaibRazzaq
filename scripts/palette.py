"""Shared dual-theme Electric Cyan & Emerald palettes and safe SVG helpers."""

from __future__ import annotations

from html import escape

PALETTES: dict[str, dict[str, str]] = {
    "dark": {
        "bg0": "#0d1117",
        "bg1": "#0f1722",
        "bg2": "#111c2b",
        "border": "#233042",
        "pill_bg": "#141e2e",
        "pill_stroke": "#26354a",
        "track": "#1b2535",
        "primary": "#38bdf8",
        "secondary": "#34d399",
        "tertiary": "#818cf8",
        "title0": "#f8fafc",
        "title1": "#bae6fd",
        "title2": "#38bdf8",
        "text": "#e6edf3",
        "subtext": "#94a3b8",
        "muted": "#8b949e",
        "grid": "#ffffff",
        "grid_opacity": "0.03",
        "node_fill": "#0d1117",
        "glow_primary_op": "0.18",
        "glow_secondary_op": "0.13",
        "badge_bg_op": "0.10",
        "badge_stroke_op": "0.28",
        "arrow_op": "0.85",
    },
    "light": {
        "bg0": "#f8fbff",
        "bg1": "#f1f7fe",
        "bg2": "#eefaf6",
        "border": "#d4e2f0",
        "pill_bg": "#eaf2fa",
        "pill_stroke": "#c5d7ea",
        "track": "#e2ecf5",
        "primary": "#0284c7",
        "secondary": "#059669",
        "tertiary": "#4f46e5",
        "title0": "#0f172a",
        "title1": "#0369a1",
        "title2": "#0284c7",
        "text": "#1e293b",
        "subtext": "#475569",
        "muted": "#64748b",
        "grid": "#0f172a",
        "grid_opacity": "0.04",
        "node_fill": "#f8fbff",
        "glow_primary_op": "0.12",
        "glow_secondary_op": "0.09",
        "badge_bg_op": "0.09",
        "badge_stroke_op": "0.26",
        "arrow_op": "0.9",
    },
}

LANG_COLORS: dict[str, dict[str, str]] = {
    "dark": {
        "Python": "#38bdf8",
        "Go": "#34d399",
        "TypeScript": "#818cf8",
        "JavaScript": "#facc15",
        "HTML": "#fb7185",
        "CSS": "#c084fc",
        "Dockerfile": "#2dd4bf",
        "Dart": "#22d3ee",
        "PLpgSQL": "#60a5fa",
        "C++": "#f472b6",
        "Shell": "#4ade80",
        "Mako": "#f97316",
        "Other": "#8b949e",
    },
    "light": {
        "Python": "#0284c7",
        "Go": "#059669",
        "TypeScript": "#4f46e5",
        "JavaScript": "#ca8a04",
        "HTML": "#e11d48",
        "CSS": "#9333ea",
        "Dockerfile": "#0d9488",
        "Dart": "#0891b2",
        "PLpgSQL": "#2563eb",
        "C++": "#db2777",
        "Shell": "#16a34a",
        "Mako": "#ea580c",
        "Other": "#64748b",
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
    """Render monospace tech pills inside a 412px card without hitting the corner arrow."""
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
