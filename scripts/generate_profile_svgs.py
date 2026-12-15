#!/usr/bin/env python3
"""Generate dual-theme Tokyo Night hero banner, Stack Bento, footer, and public project SVGs."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.palette import PALETTES, render_arrow_glyph, render_lock_glyph, render_pills, xml_text


def render_hero_svg(mode: str) -> str:
    """Render the 820x206 Tokyo Night Bento Hero command banner."""
    t = PALETTES[mode]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="820" height="206" viewBox="0 0 820 206" fill="none" role="img" aria-label="Rohaib Razzaq — Systems &amp; Full-Stack Engineer">
  <defs>
    <linearGradient id="bgHero_{mode}" x1="0" y1="0" x2="820" y2="206" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["bg1"]}"/>
      <stop offset="52%" stop-color="{t["bg0"]}"/>
      <stop offset="100%" stop-color="{t["bg2"]}"/>
    </linearGradient>
    <radialGradient id="heroGlowA_{mode}" cx="78%" cy="48%" r="48%">
      <stop offset="0%" stop-color="{t["primary"]}" stop-opacity="{t["glow_primary_op"]}"/>
      <stop offset="55%" stop-color="{t["tertiary"]}" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="{t["bg0"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="heroGlowB_{mode}" cx="22%" cy="88%" r="42%">
      <stop offset="0%" stop-color="{t["secondary"]}" stop-opacity="{t["glow_secondary_op"]}"/>
      <stop offset="100%" stop-color="{t["bg0"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="accentRule_{mode}" x1="36" y1="0" x2="260" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["primary"]}"/>
      <stop offset="60%" stop-color="{t["tertiary"]}"/>
      <stop offset="100%" stop-color="{t["secondary"]}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="arcGradA_{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["primary"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["secondary"]}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{t["tertiary"]}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="arcGradB_{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["tertiary"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["pink"]}" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="{t["primary"]}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="heroClip_{mode}">
      <rect x="0.5" y="0.5" width="819" height="205" rx="14"/>
    </clipPath>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}

      .dot-live {{ animation: pulseDot 2.8s ease-in-out infinite; transform-origin: 50px 162px; }}
      .flow-a {{ stroke-dasharray: 26 170; animation: dashA 4.0s linear infinite; }}
      .flow-b {{ stroke-dasharray: 22 160; animation: dashA 5.0s linear 1.2s infinite; }}
      .flow-c {{ stroke-dasharray: 20 150; animation: dashA 4.6s linear 2.1s infinite; }}
      .halo-a {{ animation: haloBeat 3.6s ease-in-out infinite; transform-origin: 640px 106px; }}
      .halo-b {{ animation: haloBeat 4.2s ease-in-out 1.4s infinite; transform-origin: 734px 72px; }}

      @keyframes pulseDot {{
        0%, 100% {{ opacity: 1; transform: scale(1); }}
        50% {{ opacity: 0.45; transform: scale(0.84); }}
      }}
      @keyframes dashA {{
        from {{ stroke-dashoffset: 196; }}
        to {{ stroke-dashoffset: -24; }}
      }}
      @keyframes haloBeat {{
        0%, 100% {{ opacity: 0.55; transform: scale(1); }}
        50% {{ opacity: 0.16; transform: scale(1.38); }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .dot-live, .flow-a, .flow-b, .flow-c, .halo-a, .halo-b {{ animation: none; }}
      }}
    </style>
  </defs>

  <g clip-path="url(#heroClip_{mode})">
    <rect x="0.5" y="0.5" width="819" height="205" rx="14" fill="url(#bgHero_{mode})"/>

    <!-- Subtle Tokyo Night grid -->
    <g stroke="{t["grid"]}" stroke-opacity="{t["grid_opacity"]}" stroke-width="1">
      <line x1="0" y1="52" x2="820" y2="52"/>
      <line x1="0" y1="103" x2="820" y2="103"/>
      <line x1="0" y1="154" x2="820" y2="154"/>
      <line x1="490" y1="0" x2="490" y2="206"/>
      <line x1="572" y1="0" x2="572" y2="206"/>
      <line x1="654" y1="0" x2="654" y2="206"/>
      <line x1="736" y1="0" x2="736" y2="206"/>
    </g>

    <rect x="0" y="0" width="820" height="206" fill="url(#heroGlowA_{mode})"/>
    <rect x="0" y="0" width="820" height="206" fill="url(#heroGlowB_{mode})"/>
    <rect x="36" y="1" width="224" height="2" rx="1" fill="url(#accentRule_{mode})"/>

    <!-- Left Content: Crisp Heading First (No Kicker, No Gradient Text) -->
    <text x="36" y="74" class="sans" font-size="40" font-weight="800" letter-spacing="-0.8" fill="{t["text"]}">Rohaib Razzaq</text>
    <text x="36" y="106" class="sans" font-size="14.5" font-weight="500" fill="{t["subtext"]}">Systems &amp; Full-Stack Engineer — Go, Python, TS &amp; Flutter</text>
    <text x="36" y="126" class="sans" font-size="12.2" fill="{t["muted"]}">Outreach engines, reverse-proxy WAF tooling, PDF security &amp; cross-platform apps.</text>

    <!-- Compact Status & Signal Strip -->
    <g>
      <rect x="36" y="148" width="144" height="28" rx="8" fill="{t["surface"]}" stroke="{t["pill_stroke"]}" stroke-width="1"/>
      <circle class="dot-live" cx="50" cy="162" r="3.4" fill="{t["green"]}"/>
      <text x="61" y="166" class="sans" font-size="11.2" font-weight="600" fill="{t["text"]}">OSS Contributor</text>

      <rect x="188" y="148" width="136" height="28" rx="8" fill="{t["primary"]}" fill-opacity="{t["badge_bg_op"]}" stroke="{t["primary"]}" stroke-opacity="{t["badge_stroke_op"]}" stroke-width="1"/>
      <text x="256" y="166" text-anchor="middle" class="mono" font-size="10.4" font-weight="600" fill="{t["primary"]}">Go · Python · TS</text>

      <rect x="332" y="148" width="124" height="28" rx="8" fill="{t["surface"]}" stroke="{t["pill_stroke"]}" stroke-width="1"/>
      <text x="394" y="166" text-anchor="middle" class="mono" font-size="10.4" fill="{t["subtext"]}">Remote · UTC+5</text>
    </g>

    <!-- Right Bento Sub-Frame: Tokyo Night Systems Topology -->
    <g>
      <rect x="492" y="22" width="296" height="162" rx="11" fill="{t["surface"]}" fill-opacity="0.72" stroke="{t["border"]}" stroke-width="1"/>

      <!-- Static network topology -->
      <path d="M 544 138 Q 590 112 640 106" stroke="{t["primary"]}" stroke-opacity="0.28" stroke-width="1.3"/>
      <path d="M 556 68 Q 598 84 640 106" stroke="{t["secondary"]}" stroke-opacity="0.28" stroke-width="1.3"/>
      <path d="M 640 106 Q 686 86 734 72" stroke="{t["tertiary"]}" stroke-opacity="0.30" stroke-width="1.3"/>
      <path d="M 640 106 Q 690 132 738 144" stroke="{t["pink"]}" stroke-opacity="0.28" stroke-width="1.3"/>
      <path d="M 556 68 Q 644 42 734 72" stroke="{t["border"]}" stroke-opacity="0.85" stroke-width="1"/>
      <path d="M 544 138 Q 642 166 738 144" stroke="{t["border"]}" stroke-opacity="0.85" stroke-width="1"/>

      <!-- Live animated signal flows -->
      <path class="flow-a" d="M 544 138 Q 590 112 640 106 Q 686 86 734 72" stroke="url(#arcGradA_{mode})" stroke-width="2" stroke-linecap="round"/>
      <path class="flow-b" d="M 556 68 Q 598 84 640 106 Q 690 132 738 144" stroke="url(#arcGradB_{mode})" stroke-width="1.9" stroke-linecap="round"/>
      <path class="flow-c" d="M 734 72 Q 644 42 556 68" stroke="url(#arcGradA_{mode})" stroke-width="1.5" stroke-linecap="round"/>

      <!-- Halos & Nodes -->
      <circle class="halo-a" cx="640" cy="106" r="15" stroke="{t["primary"]}" stroke-width="1.1" fill="none"/>
      <circle class="halo-b" cx="734" cy="72" r="11" stroke="{t["tertiary"]}" stroke-width="1" fill="none"/>

      <circle cx="640" cy="106" r="7" fill="{t["node_fill"]}" stroke="{t["primary"]}" stroke-width="2"/>
      <circle cx="640" cy="106" r="2.6" fill="{t["secondary"]}"/>

      <circle cx="556" cy="68" r="5" fill="{t["node_fill"]}" stroke="{t["secondary"]}" stroke-width="1.8"/>
      <circle cx="734" cy="72" r="5" fill="{t["node_fill"]}" stroke="{t["tertiary"]}" stroke-width="1.8"/>
      <circle cx="544" cy="138" r="4.8" fill="{t["node_fill"]}" stroke="{t["primary"]}" stroke-width="1.7"/>
      <circle cx="738" cy="144" r="5" fill="{t["node_fill"]}" stroke="{t["pink"]}" stroke-width="1.8"/>
      <circle cx="640" cy="158" r="3.8" fill="{t["node_fill"]}" stroke="{t["green"]}" stroke-width="1.6"/>
      <line x1="640" y1="113" x2="640" y2="154" stroke="{t["green"]}" stroke-opacity="0.32" stroke-width="1.3"/>

      <text x="530" y="64" text-anchor="end" class="mono" font-size="9" font-weight="600" fill="{t["secondary"]}">GO</text>
      <text x="745" y="75" class="mono" font-size="9" font-weight="600" fill="{t["tertiary"]}">TS</text>
      <text x="520" y="141" class="mono" font-size="9" font-weight="600" fill="{t["primary"]}">PY</text>
      <text x="748" y="147" class="mono" font-size="9" font-weight="600" fill="{t["pink"]}">CDP</text>
      <text x="651" y="161" class="mono" font-size="8.6" font-weight="600" fill="{t["green"]}">DART</text>
      <text x="640" y="90" text-anchor="middle" class="mono" font-size="8.6" font-weight="600" letter-spacing="0.8" fill="{t["muted"]}">SYSTEMS</text>
    </g>
  </g>

  <rect x="0.5" y="0.5" width="819" height="205" rx="14" stroke="{t["border"]}" stroke-width="1"/>
</svg>
"""


def render_stack_bento_svg(mode: str) -> str:
    """Render an 820x184 2x2 visual Tokyo Night Stack Bento SVG."""
    t = PALETTES[mode]
    cells = [
        {
            "title": "Languages",
            "accent": t["primary"],
            "x": 20,
            "y": 18,
            "pills": ["Go", "Python", "TypeScript", "JavaScript", "Dart", "SQL"],
        },
        {
            "title": "Backend & Data",
            "accent": t["secondary"],
            "x": 416,
            "y": 18,
            "pills": ["FastAPI", "Node.js", "PostgreSQL", "SQLite", "MongoDB"],
        },
        {
            "title": "Frontend & Mobile",
            "accent": t["tertiary"],
            "x": 20,
            "y": 98,
            "pills": ["Next.js", "React", "Tailwind", "Flutter", "WebSockets"],
        },
        {
            "title": "Systems & Tooling",
            "accent": t["green"],
            "x": 416,
            "y": 98,
            "pills": ["Docker", "Git", "Actions", "Linux", "CDP", "pytest"],
        },
    ]

    cell_svgs: list[str] = []
    for idx, cell in enumerate(cells):
        cx = cell["x"]
        cy = cell["y"]
        pill_svg = render_pills(
            cell["pills"],
            t,
            start_x=float(cx + 14),
            y=float(cy + 32),
            gap=6.0,
            max_right=float(cx + 372),
        )
        delay = 0.06 + idx * 0.07
        cell_svgs.append(
            f'  <g class="cell" style="animation-delay:{delay:.2f}s">\n'
            f'    <rect x="{cx}" y="{cy}" width="384" height="68" rx="9" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>\n'
            f'    <rect x="{cx + 14}" y="{cy + 14}" width="18" height="3" rx="1.5" fill="{cell["accent"]}"/>\n'
            f'    <text x="{cx + 39}" y="{cy + 19}" class="sans" font-size="12.5" font-weight="700" fill="{t["text"]}">{xml_text(cell["title"])}</text>\n'
            f"{pill_svg}\n"
            f"  </g>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="820" height="184" viewBox="0 0 820 184" fill="none" role="img" aria-label="Tech Stack Bento: Languages, Backend &amp; Data, Frontend &amp; Mobile, Systems &amp; Tooling">
  <defs>
    <linearGradient id="bgStack_{mode}" x1="0" y1="0" x2="820" y2="184" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["bg0"]}"/>
      <stop offset="100%" stop-color="{t["bg2"]}"/>
    </linearGradient>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      .cell {{ animation: cellIn 0.45s ease-out both; }}
      @keyframes cellIn {{
        from {{ opacity: 0; transform: translateY(3px); }}
        to {{ opacity: 1; transform: translateY(0); }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .cell {{ animation: none; }}
      }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="819" height="183" rx="13" fill="url(#bgStack_{mode})" stroke="{t["border"]}" stroke-width="1"/>

{chr(10).join(cell_svgs)}
</svg>
"""


def _card_motif(slug: str, t: dict[str, str]) -> tuple[str, str]:
    """Return card-specific animation CSS + right-side artwork inside x=316..390, y=46..82."""
    p = t["primary"]
    s = t["secondary"]
    i = t["tertiary"]
    fill = t["node_fill"]
    track = t["track"]

    if slug == "rahpdf":
        css = """
      .scan { animation: scanY 3.8s ease-in-out infinite; }
      .pulse-red { animation: softPulse 2.8s ease-in-out infinite; }
      @keyframes scanY {
        0%, 100% { transform: translateY(0); opacity: 0.9; }
        50% { transform: translateY(18px); opacity: 0.45; }
      }
      @keyframes softPulse {
        0%, 100% { opacity: 0.95; }
        50% { opacity: 0.4; }
      }
      @media (prefers-reduced-motion: reduce) {
        .scan, .pulse-red { animation: none; }
      }"""
        art = f"""
    <rect x="332" y="45" width="52" height="38" rx="5" fill="{fill}" stroke="{t["border"]}" stroke-width="1.2"/>
    <line x1="340" y1="54" x2="376" y2="54" stroke="{p}" stroke-width="1.8" stroke-linecap="round"/>
    <rect class="pulse-red" x="340" y="61" width="30" height="5" rx="2" fill="{t["pink"]}"/>
    <line x1="340" y1="73" x2="372" y2="73" stroke="{track}" stroke-width="1.8" stroke-linecap="round"/>
    <line class="scan" x1="328" y1="51" x2="388" y2="51" stroke="{p}" stroke-width="1.6" stroke-linecap="round"/>"""
        return css, art

    if slug == "beacon":
        css = """
      .tx-flow { stroke-dasharray: 16 70; animation: txMove 3.2s linear infinite; }
      .hub { animation: hubPulse 2.8s ease-in-out infinite; transform-origin: 356px 64px; }
      @keyframes txMove {
        from { stroke-dashoffset: 86; }
        to { stroke-dashoffset: 0; }
      }
      @keyframes hubPulse {
        0%, 100% { opacity: 0.85; transform: scale(1); }
        50% { opacity: 0.25; transform: scale(1.28); }
      }
      @media (prefers-reduced-motion: reduce) {
        .tx-flow, .hub { animation: none; }
      }"""
        art = f"""
    <path d="M 322 52 Q 338 58 356 64" stroke="{p}" stroke-opacity="0.35" stroke-width="1.3" fill="none"/>
    <path d="M 322 76 Q 338 70 356 64" stroke="{s}" stroke-opacity="0.35" stroke-width="1.3" fill="none"/>
    <path d="M 356 64 L 386 64" stroke="{p}" stroke-opacity="0.35" stroke-width="1.3"/>
    <path class="tx-flow" d="M 322 52 Q 338 58 356 64 L 386 64" stroke="{s}" stroke-width="1.8" fill="none" stroke-linecap="round"/>
    <circle cx="322" cy="52" r="3.6" fill="{fill}" stroke="{p}" stroke-width="1.5"/>
    <circle cx="322" cy="76" r="3.6" fill="{fill}" stroke="{s}" stroke-width="1.5"/>
    <circle cx="386" cy="64" r="4" fill="{fill}" stroke="{t["green"]}" stroke-width="1.6"/>
    <circle class="hub" cx="356" cy="64" r="9.5" stroke="{s}" stroke-width="1" fill="none"/>
    <circle cx="356" cy="64" r="5" fill="{fill}" stroke="{s}" stroke-width="1.8"/>"""
        return css, art

    if slug == "screen-mirror":
        css = """
      .cur { animation: curMove 4.2s ease-in-out infinite; }
      .wave-sig { animation: sigBlink 2.6s ease-in-out infinite; }
      @keyframes curMove {
        0%, 100% { transform: translate(0, 0); }
        50% { transform: translate(12px, -6px); }
      }
      @keyframes sigBlink {
        0%, 100% { opacity: 0.9; }
        50% { opacity: 0.35; }
      }
      @media (prefers-reduced-motion: reduce) {
        .cur, .wave-sig { animation: none; }
      }"""
        art = f"""
    <rect x="320" y="45" width="68" height="39" rx="6" fill="{fill}" stroke="{t["border"]}" stroke-width="1.2"/>
    <line x1="320" y1="55" x2="388" y2="55" stroke="{t["border"]}" stroke-width="1"/>
    <circle cx="328" cy="50" r="1.8" fill="{t["pink"]}"/>
    <circle cx="334" cy="50" r="1.8" fill="{t["amber"]}"/>
    <circle cx="340" cy="50" r="1.8" fill="{t["green"]}"/>
    <rect class="wave-sig" x="329" y="61" width="20" height="12" rx="2.5" fill="{p}" fill-opacity="0.18" stroke="{p}" stroke-width="1"/>
    <polygon class="cur" points="354,67 354,77 358,74 363,76" fill="{s}"/>"""
        return css, art

    if slug == "automatedbot":
        css = """
      .pipe { stroke-dasharray: 14 60; animation: pipeRun 3s linear infinite; }
      .gear-dot { animation: dotStep 2.4s ease-in-out infinite; }
      @keyframes pipeRun {
        from { stroke-dashoffset: 74; }
        to { stroke-dashoffset: 0; }
      }
      @keyframes dotStep {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.35; }
      }
      @media (prefers-reduced-motion: reduce) {
        .pipe, .gear-dot { animation: none; }
      }"""
        art = f"""
    <path d="M 322 52 L 354 52 L 354 74 L 382 74" stroke="{i}" stroke-opacity="0.28" stroke-width="1.6" fill="none" stroke-linejoin="round"/>
    <path class="pipe" d="M 322 52 L 354 52 L 354 74 L 382 74" stroke="{i}" stroke-width="1.8" fill="none" stroke-linejoin="round" stroke-linecap="round"/>
    <rect x="314" y="45" width="16" height="14" rx="3.5" fill="{fill}" stroke="{p}" stroke-width="1.4"/>
    <rect x="346" y="56" width="16" height="14" rx="3.5" fill="{fill}" stroke="{i}" stroke-width="1.4"/>
    <rect x="374" y="67" width="16" height="14" rx="3.5" fill="{fill}" stroke="{s}" stroke-width="1.4"/>
    <circle class="gear-dot" cx="322" cy="52" r="2.2" fill="{p}"/>
    <circle class="gear-dot" cx="354" cy="63" r="2.2" fill="{i}"/>
    <circle class="gear-dot" cx="382" cy="74" r="2.2" fill="{s}"/>"""
        return css, art

    css = """
      .card-float { animation: floatCard 4s ease-in-out infinite; }
      @keyframes floatCard {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-3px); }
      }
      @media (prefers-reduced-motion: reduce) {
        .card-float { animation: none; }
      }"""
    art = f"""
    <rect x="336" y="44" width="42" height="42" rx="7" fill="{fill}" stroke="{t["border"]}" stroke-width="1.3"/>
    <rect class="card-float" x="343" y="51" width="28" height="14" rx="3" fill="{t["green"]}" fill-opacity="0.18" stroke="{t["green"]}" stroke-width="1.1"/>
    <line x1="343" y1="71" x2="369" y2="71" stroke="{p}" stroke-width="1.8" stroke-linecap="round"/>
    <line x1="343" y1="77" x2="362" y2="77" stroke="{track}" stroke-width="1.8" stroke-linecap="round"/>"""
    return css, art


def render_project_card(
    *,
    slug: str,
    title: str,
    domain: str,
    badge_accent: str,
    desc_lines: tuple[str, str, str],
    pills: list[str],
    mode: str,
) -> str:
    """Render a dual-theme Tokyo Night public project card without eyebrows."""
    t = PALETTES[mode]
    accent = t[badge_accent]
    extra_css, motif_art = _card_motif(slug, t)
    pill_svg = render_pills(pills, t, start_x=20.0, y=148.0, gap=6.0, max_right=372.0)

    badge_w = round(max(78.0, len(domain) * 5.8 + 20.0), 1)
    badge_x = round(392.0 - badge_w, 1)
    badge_cx = round(badge_x + badge_w / 2.0, 1)
    arrow_svg = render_arrow_glyph(380.0, 153.5, t["primary"], t["arrow_op"])

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="412" height="184" viewBox="0 0 412 184" fill="none" role="img" aria-label="{xml_text(title)} — {xml_text(domain)}">
  <defs>
    <linearGradient id="bg_{slug}_{mode}" x1="0" y1="0" x2="412" y2="184" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["bg0"]}"/>
      <stop offset="100%" stop-color="{t["bg2"]}"/>
    </linearGradient>
    <radialGradient id="glow_{slug}_{mode}" cx="85%" cy="22%" r="55%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{t["bg0"]}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="clip_{slug}_{mode}">
      <rect x="0.5" y="0.5" width="411" height="183" rx="13"/>
    </clipPath>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
{extra_css}
    </style>
  </defs>

  <g clip-path="url(#clip_{slug}_{mode})">
    <rect x="0.5" y="0.5" width="411" height="183" rx="13" fill="url(#bg_{slug}_{mode})"/>
    <rect x="0" y="0" width="412" height="184" fill="url(#glow_{slug}_{mode})"/>

    <!-- Top-Right Domain Badge -->
    <rect x="{badge_x:.1f}" y="17" width="{badge_w:.1f}" height="19" rx="9.5" fill="{accent}" fill-opacity="{t["badge_bg_op"]}" stroke="{accent}" stroke-opacity="{t["badge_stroke_op"]}" stroke-width="1"/>
    <text x="{badge_cx:.1f}" y="29.5" text-anchor="middle" class="mono" font-size="8.6" font-weight="600" letter-spacing="0.5" fill="{accent}">{xml_text(domain)}</text>

    <!-- Title -->
    <text x="20" y="42" class="sans" font-size="22" font-weight="700" letter-spacing="-0.3" fill="{t["text"]}">{xml_text(title)}</text>

    <!-- Bespoke Visual Motif -->
{motif_art}

    <!-- Description -->
    <text x="20" y="82" class="sans" font-size="11.6" fill="{t["subtext"]}">{xml_text(desc_lines[0])}</text>
    <text x="20" y="99" class="sans" font-size="11.6" fill="{t["subtext"]}">{xml_text(desc_lines[1])}</text>
    <text x="20" y="116" class="sans" font-size="11.6" fill="{t["subtext"]}">{xml_text(desc_lines[2])}</text>

    <!-- Tech Pills -->
{pill_svg}

    <!-- Bottom-Right Vector Link Arrow -->
{arrow_svg}
  </g>

  <rect x="0.5" y="0.5" width="411" height="183" rx="13" stroke="{t["border"]}" stroke-width="1"/>
</svg>
"""


def render_footer_svg(mode: str) -> str:
    """Render the 820x54 Tokyo Night footer wave divider."""
    t = PALETTES[mode]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="820" height="54" viewBox="0 0 820 54" fill="none" role="img" aria-label="Footer divider">
  <defs>
    <linearGradient id="waveLine_{mode}" x1="0" y1="0" x2="820" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["primary"]}" stop-opacity="0"/>
      <stop offset="28%" stop-color="{t["primary"]}" stop-opacity="0.55"/>
      <stop offset="50%" stop-color="{t["tertiary"]}" stop-opacity="0.7"/>
      <stop offset="72%" stop-color="{t["secondary"]}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{t["secondary"]}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="shimmer_{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["primary"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["tertiary"]}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t["secondary"]}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .mono {{ font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      .pulse {{ stroke-dasharray: 85 820; animation: travel 6s linear infinite; }}
      @keyframes travel {{
        from {{ stroke-dashoffset: 905; }}
        to {{ stroke-dashoffset: -90; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .pulse {{ animation: none; stroke-opacity: 0; }}
      }}
    </style>
  </defs>
  <path d="M 18 16 Q 210 4 410 16 T 802 16" stroke="url(#waveLine_{mode})" stroke-width="1.4" fill="none"/>
  <path class="pulse" d="M 18 16 Q 210 4 410 16 T 802 16" stroke="url(#shimmer_{mode})" stroke-width="2.2" stroke-linecap="round" fill="none"/>
  <text x="410" y="42" text-anchor="middle" class="mono" font-size="10.8" letter-spacing="0.4" fill="{t["muted"]}">Engineered for clean systems, automation &amp; reliable full-stack delivery.</text>
</svg>
"""


CARDS = [
    {
        "slug": "rahpdf",
        "title": "rahpdf",
        "domain": "PDF ENGINE",
        "badge_accent": "primary",
        "desc_lines": (
            "Apache-2.0 pure-Python PDF engine with true",
            "glyph-level redaction, layout extraction, auto",
            "font matching, AcroForms & AES-256 security.",
        ),
        "pills": ["Python", "pypdf", "ReportLab", "Apache-2.0", "80 Tests"],
    },
    {
        "slug": "beacon",
        "title": "Beacon Payments",
        "domain": "FINTECH",
        "badge_accent": "secondary",
        "desc_lines": (
            "Real-time multi-branch payment confirmation &",
            "reconciliation platform with FastAPI cashier",
            "portal, PostgreSQL safety & zero drift.",
        ),
        "pills": ["Python", "FastAPI", "PostgreSQL", "SSE", "Docker"],
    },
    {
        "slug": "screen-mirror",
        "title": "Screen Mirror",
        "domain": "BROWSER CDP",
        "badge_accent": "primary",
        "desc_lines": (
            "Interactive remote Chrome mirroring over",
            "WebSocket via CDP screencast, Patchright UC,",
            "loopback auth proxy tunnel & session restore.",
        ),
        "pills": ["Python", "FastAPI", "WebSocket", "CDP", "Docker"],
    },
    {
        "slug": "automatedbot",
        "title": "AutomatedBot",
        "domain": "AUTOMATION",
        "badge_accent": "tertiary",
        "desc_lines": (
            "Python multi-channel automation & scraping",
            "workflow with session auth management,",
            "channel config & structured DB persistence.",
        ),
        "pills": ["Python", "Automation", "Auth", "SQLite"],
    },
    {
        "slug": "recipe-finder",
        "title": "Recipe Finder",
        "domain": "MOBILE",
        "badge_accent": "green",
        "desc_lines": (
            "Cross-platform mobile recipe discovery app",
            "built with Flutter, Firebase integration,",
            "and Google Sign-In authentication flow.",
        ),
        "pills": ["Flutter", "Dart", "Firebase", "OAuth"],
    },
]


def render_cyberpunk_backdrop(
    width: int,
    height: int,
    *,
    x_offset: int,
    t: dict[str, str],
    mode: str,
    uid: str,
) -> tuple[str, str]:
    """Return CSS keyframes and SVG backdrop layers for Tokyo Night cyberpunk scenes."""
    p = t["primary"]
    s = t["secondary"]
    i = t["tertiary"]
    pk = t["pink"]
    am = t["amber"]

    sky_top = "#0e101a" if mode == "dark" else "#e2e6f5"
    sky_mid = "#171929" if mode == "dark" else "#eaeefa"
    sky_low = "#251a39" if mode == "dark" else "#f1e8f8"
    bldg_back = "#141624" if mode == "dark" else "#cfd5ea"
    bldg_front = "#191b2c" if mode == "dark" else "#c2c9e2"

    grid_y = int(height * 0.62)
    h_span = width - x_offset
    mid_x = x_offset + h_span * 0.52

    horizon_lines = [
        f'<line x1="{x_offset}" y1="{grid_y + step * 7}" x2="{width}" y2="{grid_y + step * 7}" '
        f'stroke="{i}" stroke-opacity="{0.18 if mode == "dark" else 0.14}" stroke-width="0.8"/>'
        for step in range(6)
    ]
    for frac in (-0.48, -0.32, -0.18, -0.06, 0.06, 0.18, 0.32, 0.48):
        x2 = mid_x + frac * h_span * 1.45
        horizon_lines.append(
            f'<line x1="{mid_x:.1f}" y1="{grid_y}" x2="{x2:.1f}" y2="{height}" '
            f'stroke="{s}" stroke-opacity="{0.14 if mode == "dark" else 0.11}" stroke-width="0.8"/>'
        )

    towers: list[tuple[float, float, float, str]] = [
        (0.05, 0.08, 0.56, p),
        (0.14, 0.09, 0.72, pk),
        (0.24, 0.07, 0.48, s),
        (0.33, 0.10, 0.80, i),
        (0.45, 0.08, 0.62, s),
        (0.55, 0.11, 0.84, pk),
        (0.68, 0.08, 0.58, p),
        (0.77, 0.09, 0.76, i),
        (0.87, 0.08, 0.52, am),
    ]
    skyline_parts: list[str] = []
    win_idx = 0
    for idx, (fx, fw, fh, wc) in enumerate(towers):
        tx = x_offset + fx * h_span
        tw = max(20.0, fw * h_span)
        th = max(26.0, fh * (height * 0.78))
        ty = height - th
        fill_col = bldg_back if idx % 2 == 0 else bldg_front
        skyline_parts.append(
            f'<rect x="{tx:.1f}" y="{ty:.1f}" width="{tw:.1f}" height="{th:.1f}" fill="{fill_col}"/>'
        )
        # Rooftop neon strip or beacon
        skyline_parts.append(
            f'<rect x="{tx + 3:.1f}" y="{ty + 2:.1f}" width="{max(6.0, tw - 6):.1f}" height="2" rx="1" fill="{wc}" fill-opacity="0.72"/>'
        )
        rows = max(2, int(th // 14))
        cols = max(2, int(tw // 12))
        for r in range(rows):
            for c in range(cols):
                if (r + c + idx) % 3 == 0:
                    continue
                wx = tx + 5 + c * 9
                wy = ty + 8 + r * 11
                if wx + 4 < tx + tw - 4 and wy + 4 < height - 6:
                    wcol = s if (win_idx % 3 == 0) else (pk if win_idx % 3 == 1 else i)
                    delay = (win_idx % 7) * 0.45
                    skyline_parts.append(
                        f'<rect class="cyber-win" x="{wx:.1f}" y="{wy:.1f}" width="4" height="5" rx="0.8" '
                        f'fill="{wcol}" style="animation-delay:{delay:.2f}s"/>'
                    )
                    win_idx += 1

    rain_specs = [
        (0.08, 1.7, 0.0, s),
        (0.17, 2.3, 0.6, pk),
        (0.26, 2.9, 1.2, p),
        (0.35, 1.9, 0.3, s),
        (0.46, 3.1, 1.5, i),
        (0.54, 2.1, 0.8, pk),
        (0.63, 2.7, 0.2, s),
        (0.72, 1.8, 1.1, p),
        (0.81, 2.5, 0.5, pk),
        (0.91, 2.9, 1.4, s),
    ]
    rain_parts: list[str] = []
    for fx, dur, delay, col in rain_specs:
        rx = x_offset + fx * h_span
        streak_len = 16 if height < 120 else 28
        rain_parts.append(
            f'<line class="cyber-rain" x1="{rx:.1f}" y1="-28" x2="{rx - 6:.1f}" y2="{-28 + streak_len}" '
            f'stroke="{col}" stroke-width="1.3" stroke-opacity="0.58" stroke-linecap="round" '
            f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        )

    drop_dist = height + 40
    css = f"""
      .cyber-rain {{ animation: cyberRain 2.4s linear infinite; }}
      .cyber-win {{ animation: cyberWin 3.7s ease-in-out infinite; }}
      .cyber-scan {{ animation: cyberScan 7.5s linear infinite; }}
      @keyframes cyberRain {{
        0% {{ transform: translate(0px, 0px); opacity: 0; }}
        15% {{ opacity: 0.72; }}
        85% {{ opacity: 0.65; }}
        100% {{ transform: translate(-18px, {drop_dist}px); opacity: 0; }}
      }}
      @keyframes cyberWin {{
        0%, 100% {{ opacity: 0.75; }}
        50% {{ opacity: 0.22; }}
      }}
      @keyframes cyberScan {{
        0% {{ transform: translateY(-24px); opacity: 0; }}
        15% {{ opacity: 0.24; }}
        85% {{ opacity: 0.2; }}
        100% {{ transform: translateY({height + 24}px); opacity: 0; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .cyber-rain, .cyber-win, .cyber-scan {{ animation: none; }}
      }}"""

    art = f"""
    <defs>
      <linearGradient id="cyberSky_{uid}_{mode}" x1="0" y1="0" x2="{width}" y2="{height}" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stop-color="{sky_top}"/>
        <stop offset="55%" stop-color="{sky_mid}"/>
        <stop offset="100%" stop-color="{sky_low}"/>
      </linearGradient>
      <radialGradient id="cyberGlow_{uid}_{mode}" cx="75%" cy="62%" r="52%">
        <stop offset="0%" stop-color="{pk}" stop-opacity="{0.22 if mode == "dark" else 0.14}"/>
        <stop offset="55%" stop-color="{i}" stop-opacity="{0.12 if mode == "dark" else 0.08}"/>
        <stop offset="100%" stop-color="{sky_top}" stop-opacity="0"/>
      </radialGradient>
    </defs>
    <rect x="0" y="0" width="{width}" height="{height}" fill="url(#cyberSky_{uid}_{mode})"/>
    <rect x="0" y="0" width="{width}" height="{height}" fill="url(#cyberGlow_{uid}_{mode})"/>
    <g>{''.join(horizon_lines)}</g>
    <g>{''.join(skyline_parts)}</g>
    <g>{''.join(rain_parts)}</g>
    <rect class="cyber-scan" x="0" y="0" width="{width}" height="18" fill="{s}" fill-opacity="0.06"/>"""
    return css, art


def render_drawer_oss_moon_svg(mode: str) -> str:
    """Render 804x92 drawer header card with drifting moon through layered clouds."""
    t = PALETTES[mode]
    sky_top = "#111320" if mode == "dark" else "#d8e0f4"
    sky_mid = "#1a1b26" if mode == "dark" else "#eaeff9"
    sky_end = "#24283b" if mode == "dark" else "#f5f6fa"
    moon_fill = "#e6ecff" if mode == "dark" else "#ffffff"
    moon_crater = "#b4c3f0" if mode == "dark" else "#cfd8f0"
    cloud_back = "#343b58" if mode == "dark" else "#c7d2ec"
    cloud_front = "#565f89" if mode == "dark" else "#ffffff"

    stars = [
        (430, 18, 1.3, 2.9, 0.2),
        (468, 34, 1.0, 3.7, 0.9),
        (512, 16, 1.5, 4.3, 0.4),
        (548, 28, 1.1, 5.3, 1.3),
        (594, 15, 1.4, 3.1, 0.7),
        (638, 26, 1.2, 4.7, 1.6),
        (678, 18, 1.5, 3.7, 0.3),
        (716, 36, 1.0, 2.9, 1.1),
        (742, 20, 1.3, 5.3, 0.5),
        (488, 66, 1.1, 4.3, 1.2),
        (618, 72, 1.2, 3.1, 0.8),
        (706, 68, 1.3, 4.7, 1.9),
    ]
    star_svg = "\n    ".join(
        f'<circle class="moon-star" cx="{sx}" cy="{sy}" r="{sr}" fill="{t["secondary"]}" '
        f'style="animation-duration:{dur:.1f}s;animation-delay:{del_s:.1f}s"/>'
        for sx, sy, sr, dur, del_s in stars
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="804" height="92" viewBox="0 0 804 92" fill="none" role="img" aria-label="More Open-Source &amp; Public Builds — 8 projects, click to expand">
  <defs>
    <linearGradient id="moonSky_{mode}" x1="0" y1="0" x2="804" y2="92" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{sky_mid}"/>
      <stop offset="52%" stop-color="{sky_top}"/>
      <stop offset="100%" stop-color="{sky_end}"/>
    </linearGradient>
    <linearGradient id="moonScrim_{mode}" x1="0" y1="0" x2="540" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["bg0"]}" stop-opacity="0.96"/>
      <stop offset="72%" stop-color="{t["bg0"]}" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="{t["bg0"]}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="moonGlow_{mode}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t["secondary"]}" stop-opacity="{0.42 if mode == "dark" else 0.55}"/>
      <stop offset="55%" stop-color="{t["primary"]}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{sky_top}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="clipMoon_{mode}">
      <rect x="0.5" y="0.5" width="803" height="91" rx="12"/>
    </clipPath>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      .moon-star {{ animation: starTwinkle 3.7s ease-in-out infinite; }}
      .moon-orb {{ animation: moonDrift 23s ease-in-out infinite; }}
      .cloud-a {{ animation: cloudDriftA 37s linear infinite; }}
      .cloud-b {{ animation: cloudDriftB 29s linear infinite; }}
      .cloud-c {{ animation: cloudDriftC 19s ease-in-out infinite; }}
      .chev {{ animation: chevBob 2.6s ease-in-out infinite; }}
      @keyframes starTwinkle {{
        0%, 100% {{ opacity: 0.9; }}
        50% {{ opacity: 0.2; }}
      }}
      @keyframes moonDrift {{
        0%, 100% {{ transform: translate(0px, 0px); }}
        25% {{ transform: translate(48px, -11px); }}
        55% {{ transform: translate(86px, 8px); }}
        80% {{ transform: translate(24px, 12px); }}
      }}
      @keyframes cloudDriftA {{
        0% {{ transform: translateX(-60px); }}
        100% {{ transform: translateX(130px); }}
      }}
      @keyframes cloudDriftB {{
        0% {{ transform: translateX(90px); }}
        100% {{ transform: translateX(-110px); }}
      }}
      @keyframes cloudDriftC {{
        0%, 100% {{ transform: translate(0px, 0px); opacity: 0.34; }}
        50% {{ transform: translate(38px, -5px); opacity: 0.16; }}
      }}
      @keyframes chevBob {{
        0%, 100% {{ transform: translateY(0); }}
        50% {{ transform: translateY(2px); }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .moon-star, .moon-orb, .cloud-a, .cloud-b, .cloud-c, .chev {{ animation: none; }}
      }}
    </style>
  </defs>

  <g clip-path="url(#clipMoon_{mode})">
    <rect x="0.5" y="0.5" width="803" height="91" rx="12" fill="url(#moonSky_{mode})"/>

    <!-- Twinkling Starfield -->
    {star_svg}

    <!-- Distant Cloud Layer Behind Moon -->
    <g class="cloud-a" opacity="0.32">
      <path d="M405 64c0-10 9-18 20-18 5 0 10 2 14 5 5-9 15-15 26-15 16 0 29 12 31 28h12c9 0 16 7 16 15H405z" fill="{cloud_back}"/>
      <path d="M600 58c0-9 8-16 17-16 4 0 8 1 11 4 4-8 13-13 23-13 13 0 24 10 26 25h11c7 0 13 5 13 12H600z" fill="{cloud_back}"/>
    </g>

    <!-- Drifting Luminous Moon -->
    <g class="moon-orb">
      <circle cx="520" cy="40" r="36" fill="url(#moonGlow_{mode})"/>
      <circle cx="520" cy="40" r="15.5" fill="{moon_fill}"/>
      <circle cx="515" cy="35" r="2.6" fill="{moon_crater}" fill-opacity="0.55"/>
      <circle cx="524" cy="44" r="3.4" fill="{moon_crater}" fill-opacity="0.45"/>
      <circle cx="525" cy="34" r="1.5" fill="{moon_crater}" fill-opacity="0.5"/>
    </g>

    <!-- Foreground Wispy Clouds Passing Over Moon -->
    <g class="cloud-b" opacity="0.28">
      <path d="M478 72c0-11 10-20 22-20 6 0 11 2 15 6 6-10 17-17 30-17 18 0 32 13 34 31h14c9 0 17 7 17 16H478z" fill="{cloud_front}"/>
    </g>
    <g class="cloud-c" opacity="0.26">
      <path d="M565 44c0-7 7-13 15-13 4 0 8 2 11 4 4-7 12-11 21-11 12 0 22 9 24 20h10c6 0 11 5 11 10H565z" fill="{cloud_front}"/>
    </g>

    <!-- Contrast Scrim & Crisp Foreground Copy -->
    <rect x="0" y="0" width="540" height="92" fill="url(#moonScrim_{mode})"/>
    <rect x="1" y="18" width="3.5" height="56" rx="1.75" fill="{t["secondary"]}"/>
    <text x="24" y="42" class="sans" font-size="16.5" font-weight="700" fill="{t["text"]}">More Open-Source &amp; Public Builds</text>
    <text x="24" y="63" class="sans" font-size="11.5" fill="{t["subtext"]}">8 contributed &amp; flagship public repositories — click to expand</text>

    <!-- Right Count Pill + Chevron -->
    <rect x="646" y="34" width="104" height="24" rx="12" fill="{t["surface"]}" fill-opacity="0.92" stroke="{t["pill_stroke"]}" stroke-width="1"/>
    <text x="698" y="49.5" text-anchor="middle" class="mono" font-size="9.2" font-weight="600" letter-spacing="0.5" fill="{t["secondary"]}">8 PROJECTS</text>
    <polyline class="chev" points="766,42 772,49 778,42" stroke="{t["secondary"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
  </g>

  <rect x="0.5" y="0.5" width="803" height="91" rx="12" stroke="{t["border"]}" stroke-width="1"/>
</svg>
"""


def render_drawer_private_cyber_svg(mode: str) -> str:
    """Render 804x92 drawer header card with Tokyo Night cyberpunk skyline & neon rain."""
    t = PALETTES[mode]
    extra_css, backdrop_art = render_cyberpunk_backdrop(
        804, 92, x_offset=415, t=t, mode=mode, uid="hdr"
    )
    lock_svg = render_lock_glyph(658.5, 39.2, t["pink"], scale=0.9)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="804" height="92" viewBox="0 0 804 92" fill="none" role="img" aria-label="More Private Production Systems — 2 projects, click to expand">
  <defs>
    <linearGradient id="cyberScrim_{mode}" x1="0" y1="0" x2="540" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["bg0"]}" stop-opacity="0.97"/>
      <stop offset="72%" stop-color="{t["bg0"]}" stop-opacity="0.78"/>
      <stop offset="100%" stop-color="{t["bg0"]}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="clipCyberHdr_{mode}">
      <rect x="0.5" y="0.5" width="803" height="91" rx="12"/>
    </clipPath>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      .chev {{ animation: cyberChev 2.6s ease-in-out infinite; }}
      @keyframes cyberChev {{
        0%, 100% {{ transform: translateY(0); }}
        50% {{ transform: translateY(2px); }}
      }}
{extra_css}
      @media (prefers-reduced-motion: reduce) {{
        .chev {{ animation: none; }}
      }}
    </style>
  </defs>

  <g clip-path="url(#clipCyberHdr_{mode})">
{backdrop_art}

    <rect x="0" y="0" width="540" height="92" fill="url(#cyberScrim_{mode})"/>
    <rect x="1" y="18" width="3.5" height="56" rx="1.75" fill="{t["pink"]}"/>
    <text x="24" y="42" class="sans" font-size="16.5" font-weight="700" fill="{t["text"]}">More Private Production Systems</text>
    <text x="24" y="63" class="sans" font-size="11.5" fill="{t["subtext"]}">SaferWeb-Automation &amp; relay-Ai-automation-browser — click to expand</text>

    <rect x="646" y="34" width="104" height="24" rx="12" fill="{t["surface"]}" fill-opacity="0.92" stroke="{t["pink"]}" stroke-opacity="0.48" stroke-width="1"/>
{lock_svg}
    <text x="706" y="49.5" text-anchor="middle" class="mono" font-size="9.1" font-weight="600" letter-spacing="0.5" fill="{t["pink"]}">2 PRIVATE</text>
    <polyline class="chev" points="766,42 772,49 778,42" stroke="{t["pink"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
  </g>

  <rect x="0.5" y="0.5" width="803" height="91" rx="12" stroke="{t["border"]}" stroke-width="1"/>
</svg>
"""


def render_drawer_snake_neon_svg(mode: str) -> str:
    """Render 804x76 slim drawer header card with animated Tokyo Night snake track."""
    t = PALETTES[mode]
    cells: list[str] = []
    for col in range(11):
        for row in range(3):
            cx = 442 + col * 16
            cy = 20 + row * 14
            fill = t["surface"] if (col + row) % 3 else t["track"]
            cells.append(
                f'<rect x="{cx}" y="{cy}" width="11" height="11" rx="2.5" fill="{fill}" stroke="{t["border"]}" stroke-width="0.7"/>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="804" height="76" viewBox="0 0 804 76" fill="none" role="img" aria-label="Animated Contribution Snake (Tokyo Night) — click to expand">
  <defs>
    <linearGradient id="snakeBg_{mode}" x1="0" y1="0" x2="804" y2="76" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["bg0"]}"/>
      <stop offset="100%" stop-color="{t["bg2"]}"/>
    </linearGradient>
    <linearGradient id="snakeTrail_{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["tertiary"]}"/>
      <stop offset="100%" stop-color="{t["secondary"]}"/>
    </linearGradient>
    <clipPath id="clipSnakeHdr_{mode}">
      <rect x="0.5" y="0.5" width="803" height="75" rx="12"/>
    </clipPath>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      .snake-path {{ stroke-dasharray: 54 220; animation: snakeRun 4.6s linear infinite; }}
      .chev {{ animation: snakeChev 2.6s ease-in-out infinite; }}
      @keyframes snakeRun {{
        from {{ stroke-dashoffset: 274; }}
        to {{ stroke-dashoffset: 0; }}
      }}
      @keyframes snakeChev {{
        0%, 100% {{ transform: translateY(0); }}
        50% {{ transform: translateY(2px); }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .snake-path, .chev {{ animation: none; }}
      }}
    </style>
  </defs>

  <g clip-path="url(#clipSnakeHdr_{mode})">
    <rect x="0.5" y="0.5" width="803" height="75" rx="12" fill="url(#snakeBg_{mode})"/>
    <rect x="1" y="15" width="3.5" height="46" rx="1.75" fill="{t["tertiary"]}"/>

    <text x="24" y="34" class="sans" font-size="16" font-weight="700" fill="{t["text"]}">Animated Contribution Snake</text>
    <text x="24" y="53" class="sans" font-size="11.2" fill="{t["subtext"]}">Tokyo Night live contribution skyline snake — click to expand</text>

    <!-- Contribution Grid Track + Neon Snake -->
    <g>{''.join(cells)}</g>
    <path d="M 447 25 H 495 V 53 H 543 V 39 H 607" stroke="{t["tertiary"]}" stroke-opacity="0.22" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    <path class="snake-path" d="M 447 25 H 495 V 53 H 543 V 39 H 607" stroke="url(#snakeTrail_{mode})" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>

    <rect x="646" y="26" width="104" height="24" rx="12" fill="{t["surface"]}" stroke="{t["pill_stroke"]}" stroke-width="1"/>
    <text x="698" y="41.5" text-anchor="middle" class="mono" font-size="9.0" font-weight="600" letter-spacing="0.5" fill="{t["tertiary"]}">TOKYO NIGHT</text>
    <polyline class="chev" points="766,35 772,42 778,35" stroke="{t["tertiary"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
  </g>

  <rect x="0.5" y="0.5" width="803" height="75" rx="12" stroke="{t["border"]}" stroke-width="1"/>
</svg>
"""


def main() -> None:
    """Generate all Tokyo Night static dual-theme SVG assets."""
    assets_dir = REPO_ROOT / "assets"
    cards_dir = assets_dir / "cards"
    cards_dir.mkdir(parents=True, exist_ok=True)

    for mode in ("dark", "light"):
        (assets_dir / f"hero-{mode}.svg").write_text(render_hero_svg(mode), encoding="utf-8")
        (assets_dir / f"stack-bento-{mode}.svg").write_text(
            render_stack_bento_svg(mode), encoding="utf-8"
        )
        (assets_dir / f"footer-{mode}.svg").write_text(render_footer_svg(mode), encoding="utf-8")
        (assets_dir / f"drawer-oss-moon-{mode}.svg").write_text(
            render_drawer_oss_moon_svg(mode), encoding="utf-8"
        )
        (assets_dir / f"drawer-private-cyber-{mode}.svg").write_text(
            render_drawer_private_cyber_svg(mode), encoding="utf-8"
        )
        (assets_dir / f"drawer-snake-neon-{mode}.svg").write_text(
            render_drawer_snake_neon_svg(mode), encoding="utf-8"
        )
        for card in CARDS:
            svg = render_project_card(**card, mode=mode)
            (cards_dir / f"{card['slug']}-{mode}.svg").write_text(svg, encoding="utf-8")

    print("Generated hero, stack-bento, footer, 3 drawer headers, and 5 public card pairs (22 SVGs).")


if __name__ == "__main__":
    main()
