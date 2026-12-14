#!/usr/bin/env python3
"""Generate dual-theme animated hero, 5 project showcase cards, and footer divider SVGs."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.palette import PALETTES, render_pills, xml_text


def render_hero_svg(mode: str) -> str:
    t = PALETTES[mode]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="216" viewBox="0 0 900 216" fill="none" role="img" aria-label="Rohaib Razzaq — Software Engineer">
  <defs>
    <linearGradient id="bgHero_{mode}" x1="0" y1="0" x2="900" y2="216" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["bg0"]}"/>
      <stop offset="55%" stop-color="{t["bg1"]}"/>
      <stop offset="100%" stop-color="{t["bg2"]}"/>
    </linearGradient>
    <radialGradient id="cyanGlow_{mode}" cx="78%" cy="46%" r="44%">
      <stop offset="0%" stop-color="{t["primary"]}" stop-opacity="{t["glow_primary_op"]}"/>
      <stop offset="52%" stop-color="{t["secondary"]}" stop-opacity="0.07"/>
      <stop offset="100%" stop-color="{t["bg0"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="emeraldGlow_{mode}" cx="62%" cy="84%" r="34%">
      <stop offset="0%" stop-color="{t["secondary"]}" stop-opacity="{t["glow_secondary_op"]}"/>
      <stop offset="100%" stop-color="{t["bg0"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="titleGrad_{mode}" x1="46" y1="72" x2="400" y2="112" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["title0"]}"/>
      <stop offset="60%" stop-color="{t["title1"]}"/>
      <stop offset="100%" stop-color="{t["title2"]}"/>
    </linearGradient>
    <linearGradient id="accentBar_{mode}" x1="46" y1="0" x2="210" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["primary"]}"/>
      <stop offset="55%" stop-color="{t["secondary"]}"/>
      <stop offset="100%" stop-color="{t["tertiary"]}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="pulseCyan_{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["primary"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["primary"]}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{t["secondary"]}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="pulseEmerald_{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["secondary"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["secondary"]}" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="{t["primary"]}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="heroClip_{mode}">
      <rect x="0.5" y="0.5" width="899" height="215" rx="14"/>
    </clipPath>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}

      .fade-1 {{ animation: fadeUp 0.65s ease-out both; }}
      .fade-2 {{ animation: fadeUp 0.75s ease-out 0.1s both; }}
      .fade-3 {{ animation: fadeUp 0.8s ease-out 0.2s both; }}
      .fade-4 {{ animation: fadeUp 0.85s ease-out 0.3s both; }}

      .dot-live {{ animation: pulseDot 2.6s ease-in-out infinite; transform-origin: 60px 44px; }}
      .orb-breathe {{ animation: orbFloat 7s ease-in-out infinite; }}
      .flow-1 {{ stroke-dasharray: 28 190; animation: flowDash 4.2s linear infinite; }}
      .flow-2 {{ stroke-dasharray: 24 210; animation: flowDash 5.4s linear 1.1s infinite; }}
      .flow-3 {{ stroke-dasharray: 22 180; animation: flowDash 4.8s linear 2.2s infinite; }}
      .flow-4 {{ stroke-dasharray: 20 170; animation: flowDash 5.8s linear 0.6s infinite; }}
      .ring-1 {{ animation: haloPulse 3.6s ease-in-out infinite; transform-origin: 730px 104px; }}
      .ring-2 {{ animation: haloPulse 4.4s ease-in-out 1.4s infinite; transform-origin: 646px 66px; }}
      .ring-3 {{ animation: haloPulse 4.0s ease-in-out 2.1s infinite; transform-origin: 822px 148px; }}

      @keyframes fadeUp {{
        from {{ opacity: 0; transform: translateY(7px); }}
        to {{ opacity: 1; transform: translateY(0); }}
      }}
      @keyframes pulseDot {{
        0%, 100% {{ opacity: 1; transform: scale(1); }}
        50% {{ opacity: 0.45; transform: scale(0.85); }}
      }}
      @keyframes orbFloat {{
        0%, 100% {{ opacity: 0.9; }}
        50% {{ opacity: 0.55; }}
      }}
      @keyframes flowDash {{
        from {{ stroke-dashoffset: 220; }}
        to {{ stroke-dashoffset: -40; }}
      }}
      @keyframes haloPulse {{
        0%, 100% {{ opacity: 0.55; transform: scale(1); }}
        50% {{ opacity: 0.14; transform: scale(1.45); }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .fade-1, .fade-2, .fade-3, .fade-4, .dot-live, .orb-breathe,
        .flow-1, .flow-2, .flow-3, .flow-4, .ring-1, .ring-2, .ring-3 {{
          animation: none;
        }}
      }}
    </style>
  </defs>

  <g clip-path="url(#heroClip_{mode})">
    <rect x="0.5" y="0.5" width="899" height="215" rx="14" fill="url(#bgHero_{mode})"/>

    <!-- Subtle geometric grid -->
    <g stroke="{t["grid"]}" stroke-opacity="{t["grid_opacity"]}" stroke-width="1">
      <line x1="0" y1="54" x2="900" y2="54"/>
      <line x1="0" y1="108" x2="900" y2="108"/>
      <line x1="0" y1="162" x2="900" y2="162"/>
      <line x1="600" y1="0" x2="600" y2="216"/>
      <line x1="675" y1="0" x2="675" y2="216"/>
      <line x1="750" y1="0" x2="750" y2="216"/>
      <line x1="825" y1="0" x2="825" y2="216"/>
    </g>

    <!-- Atmospheric cyan & emerald glows -->
    <rect class="orb-breathe" x="0" y="0" width="900" height="216" fill="url(#cyanGlow_{mode})"/>
    <rect x="0" y="0" width="900" height="216" fill="url(#emeraldGlow_{mode})"/>

    <!-- Top accent shimmer bar -->
    <rect x="46" y="1" width="170" height="2" rx="1" fill="url(#accentBar_{mode})"/>

    <!-- Right-side Systems & Automation Constellation -->
    <g>
      <path d="M 616 146 Q 666 116 730 104" stroke="{t["primary"]}" stroke-opacity="0.22" stroke-width="1.3"/>
      <path d="M 646 66 Q 690 80 730 104" stroke="{t["secondary"]}" stroke-opacity="0.22" stroke-width="1.3"/>
      <path d="M 730 104 Q 782 78 836 58" stroke="{t["primary"]}" stroke-opacity="0.22" stroke-width="1.3"/>
      <path d="M 730 104 Q 778 130 822 148" stroke="{t["tertiary"]}" stroke-opacity="0.24" stroke-width="1.3"/>
      <path d="M 646 66 Q 742 36 836 58" stroke="{t["border"]}" stroke-opacity="0.55" stroke-width="1"/>
      <path d="M 616 146 Q 716 184 822 148" stroke="{t["border"]}" stroke-opacity="0.55" stroke-width="1"/>
      <path d="M 730 104 Q 716 148 708 176" stroke="{t["secondary"]}" stroke-opacity="0.18" stroke-width="1.2"/>

      <path class="flow-1" d="M 616 146 Q 666 116 730 104 Q 782 78 836 58" stroke="url(#pulseCyan_{mode})" stroke-width="2" stroke-linecap="round"/>
      <path class="flow-2" d="M 646 66 Q 690 80 730 104 Q 778 130 822 148" stroke="url(#pulseEmerald_{mode})" stroke-width="1.8" stroke-linecap="round"/>
      <path class="flow-3" d="M 836 58 Q 742 36 646 66" stroke="url(#pulseCyan_{mode})" stroke-width="1.5" stroke-linecap="round"/>
      <path class="flow-4" d="M 822 148 Q 716 184 616 146" stroke="url(#pulseEmerald_{mode})" stroke-width="1.5" stroke-linecap="round"/>

      <circle class="ring-1" cx="730" cy="104" r="15" stroke="{t["primary"]}" stroke-width="1.1" fill="none"/>
      <circle class="ring-2" cx="646" cy="66" r="10" stroke="{t["secondary"]}" stroke-width="1" fill="none"/>
      <circle class="ring-3" cx="822" cy="148" r="11" stroke="{t["tertiary"]}" stroke-width="1" fill="none"/>

      <circle cx="730" cy="104" r="6.5" fill="{t["node_fill"]}" stroke="{t["primary"]}" stroke-width="2"/>
      <circle cx="730" cy="104" r="2.5" fill="{t["primary"]}"/>

      <circle cx="646" cy="66" r="4.5" fill="{t["node_fill"]}" stroke="{t["secondary"]}" stroke-width="1.7"/>
      <circle cx="836" cy="58" r="4.5" fill="{t["node_fill"]}" stroke="{t["primary"]}" stroke-width="1.7"/>
      <circle cx="616" cy="146" r="4" fill="{t["node_fill"]}" stroke="{t["primary"]}" stroke-width="1.5"/>
      <circle cx="822" cy="148" r="5" fill="{t["node_fill"]}" stroke="{t["tertiary"]}" stroke-width="1.8"/>
      <circle cx="708" cy="176" r="3.5" fill="{t["node_fill"]}" stroke="{t["secondary"]}" stroke-width="1.5"/>

      <text x="742" y="99" class="mono" font-size="9.5" fill="{t["primary"]}" fill-opacity="0.82">SYNC</text>
      <text x="618" y="54" class="mono" font-size="9" fill="{t["secondary"]}" fill-opacity="0.78">API</text>
      <text x="808" y="45" class="mono" font-size="9" fill="{t["muted"]}" fill-opacity="0.85">PDF</text>
      <text x="833" y="151" class="mono" font-size="9" fill="{t["tertiary"]}" fill-opacity="0.82">CDP</text>
    </g>

    <!-- Left Content -->
    <g class="fade-1">
      <rect x="46" y="31" width="286" height="26" rx="13" fill="{t["pill_bg"]}" stroke="{t["pill_stroke"]}" stroke-width="1"/>
      <circle class="dot-live" cx="60" cy="44" r="3.5" fill="{t["secondary"]}"/>
      <text x="72" y="47.5" class="mono" font-size="10.2" font-weight="600" letter-spacing="0.8" fill="{t["text"]}">GO · PYTHON · FULL-STACK SYSTEMS</text>
    </g>

    <g class="fade-2">
      <text x="46" y="106" class="sans" font-size="42" font-weight="700" letter-spacing="-0.8" fill="url(#titleGrad_{mode})">Rohaib Razzaq</text>
    </g>

    <g class="fade-3">
      <text x="46" y="137" class="sans" font-size="15" font-weight="400" fill="{t["subtext"]}">Software Engineer — Go, Python &amp; Full-Stack Systems.</text>
    </g>

    <g class="fade-4">
      <rect x="46" y="159" width="246" height="27" rx="7" fill="{t["primary"]}" fill-opacity="{t["badge_bg_op"]}" stroke="{t["primary"]}" stroke-opacity="{t["badge_stroke_op"]}" stroke-width="1"/>
      <text x="58" y="176.5" class="mono" font-size="11" fill="{t["primary"]}">Go · Python · TS · Next.js</text>

      <rect x="302" y="159" width="154" height="27" rx="7" fill="{t["secondary"]}" fill-opacity="{t["badge_bg_op"]}" stroke="{t["secondary"]}" stroke-opacity="{t["badge_stroke_op"]}" stroke-width="1"/>
      <text x="314" y="176.5" class="mono" font-size="11" fill="{t["secondary"]}">Open Source Builder</text>

      <rect x="466" y="159" width="120" height="27" rx="7" fill="{t["pill_bg"]}" stroke="{t["pill_stroke"]}" stroke-width="1"/>
      <text x="478" y="176.5" class="mono" font-size="11" fill="{t["text"]}">Remote · UTC+5</text>
    </g>
  </g>

  <rect x="0.5" y="0.5" width="899" height="215" rx="14" stroke="{t["border"]}" stroke-width="1"/>
</svg>
"""


def _card_motif(slug: str, t: dict[str, str]) -> tuple[str, str]:
    """Return card-specific animation CSS + top-right SVG artwork."""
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
        50% { transform: translateY(28px); opacity: 0.45; }
      }
      @keyframes softPulse {
        0%, 100% { opacity: 0.95; }
        50% { opacity: 0.4; }
      }
      @media (prefers-reduced-motion: reduce) {
        .scan, .pulse-red { animation: none; }
      }"""
        art = f"""
    <rect x="326" y="20" width="54" height="62" rx="6" fill="{fill}" stroke="{t["border"]}" stroke-width="1.3"/>
    <line x1="335" y1="32" x2="371" y2="32" stroke="{p}" stroke-width="2" stroke-linecap="round"/>
    <line x1="335" y1="41" x2="365" y2="41" stroke="{track}" stroke-width="2" stroke-linecap="round"/>
    <rect class="pulse-red" x="335" y="48" width="32" height="6" rx="2" fill="{s}"/>
    <line x1="335" y1="62" x2="368" y2="62" stroke="{track}" stroke-width="2" stroke-linecap="round"/>
    <line class="scan" x1="322" y1="30" x2="384" y2="30" stroke="{p}" stroke-width="1.8" stroke-linecap="round" stroke-opacity="0.85"/>"""
        return css, art

    if slug == "beacon":
        css = """
      .tx-flow { stroke-dasharray: 18 80; animation: txMove 3.2s linear infinite; }
      .hub { animation: hubPulse 2.8s ease-in-out infinite; transform-origin: 355px 48px; }
      @keyframes txMove {
        from { stroke-dashoffset: 98; }
        to { stroke-dashoffset: 0; }
      }
      @keyframes hubPulse {
        0%, 100% { opacity: 0.85; transform: scale(1); }
        50% { opacity: 0.25; transform: scale(1.3); }
      }
      @media (prefers-reduced-motion: reduce) {
        .tx-flow, .hub { animation: none; }
      }"""
        art = f"""
    <path d="M 310 34 Q 332 42 355 48" stroke="{p}" stroke-opacity="0.35" stroke-width="1.4" fill="none"/>
    <path d="M 310 64 Q 332 56 355 48" stroke="{s}" stroke-opacity="0.35" stroke-width="1.4" fill="none"/>
    <path d="M 355 48 L 386 48" stroke="{p}" stroke-opacity="0.35" stroke-width="1.4"/>
    <path class="tx-flow" d="M 310 34 Q 332 42 355 48 L 386 48" stroke="{p}" stroke-width="2" fill="none" stroke-linecap="round"/>
    <circle cx="310" cy="34" r="4" fill="{fill}" stroke="{p}" stroke-width="1.6"/>
    <circle cx="310" cy="64" r="4" fill="{fill}" stroke="{s}" stroke-width="1.6"/>
    <circle cx="386" cy="48" r="4.5" fill="{fill}" stroke="{s}" stroke-width="1.8"/>
    <circle class="hub" cx="355" cy="48" r="11" stroke="{s}" stroke-width="1.1" fill="none"/>
    <circle cx="355" cy="48" r="6" fill="{fill}" stroke="{s}" stroke-width="2"/>"""
        return css, art

    if slug == "screen-mirror":
        css = """
      .cur { animation: curMove 4.4s ease-in-out infinite; }
      .wave-sig { animation: sigBlink 2.6s ease-in-out infinite; }
      @keyframes curMove {
        0%, 100% { transform: translate(0, 0); }
        50% { transform: translate(16px, -8px); }
      }
      @keyframes sigBlink {
        0%, 100% { opacity: 0.9; }
        50% { opacity: 0.35; }
      }
      @media (prefers-reduced-motion: reduce) {
        .cur, .wave-sig { animation: none; }
      }"""
        art = f"""
    <rect x="308" y="22" width="78" height="52" rx="7" fill="{fill}" stroke="{t["border"]}" stroke-width="1.3"/>
    <line x1="308" y1="34" x2="386" y2="34" stroke="{t["border"]}" stroke-width="1"/>
    <circle cx="317" cy="28" r="2" fill="{p}"/>
    <circle cx="324" cy="28" r="2" fill="{s}"/>
    <circle cx="331" cy="28" r="2" fill="{t["muted"]}"/>
    <rect class="wave-sig" x="318" y="42" width="24" height="14" rx="3" fill="{p}" fill-opacity="0.18" stroke="{p}" stroke-width="1"/>
    <polygon class="cur" points="348,54 348,66 353,62 358,64" fill="{s}"/>"""
        return css, art

    if slug == "automatedbot":
        css = """
      .pipe { stroke-dasharray: 16 70; animation: pipeRun 3s linear infinite; }
      .gear-dot { animation: dotStep 2.4s ease-in-out infinite; }
      @keyframes pipeRun {
        from { stroke-dashoffset: 86; }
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
    <path d="M 308 32 L 344 32 L 344 58 L 382 58" stroke="{p}" stroke-opacity="0.25" stroke-width="1.8" fill="none" stroke-linejoin="round"/>
    <path class="pipe" d="M 308 32 L 344 32 L 344 58 L 382 58" stroke="{s}" stroke-width="2" fill="none" stroke-linejoin="round" stroke-linecap="round"/>
    <rect x="298" y="24" width="18" height="16" rx="4" fill="{fill}" stroke="{p}" stroke-width="1.5"/>
    <rect x="335" y="38" width="18" height="16" rx="4" fill="{fill}" stroke="{i}" stroke-width="1.5"/>
    <rect x="372" y="50" width="18" height="16" rx="4" fill="{fill}" stroke="{s}" stroke-width="1.5"/>
    <circle class="gear-dot" cx="307" cy="32" r="2.5" fill="{p}"/>
    <circle class="gear-dot" cx="344" cy="46" r="2.5" fill="{i}"/>
    <circle class="gear-dot" cx="381" cy="58" r="2.5" fill="{s}"/>"""
        return css, art

    css = """
      .card-float { animation: floatCard 4s ease-in-out infinite; }
      @keyframes floatCard {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-4px); }
      }
      @media (prefers-reduced-motion: reduce) {
        .card-float { animation: none; }
      }"""
    art = f"""
    <rect x="330" y="18" width="44" height="62" rx="8" fill="{fill}" stroke="{t["border"]}" stroke-width="1.4"/>
    <line x1="346" y1="24" x2="358" y2="24" stroke="{t["muted"]}" stroke-width="1.5" stroke-linecap="round"/>
    <rect class="card-float" x="336" y="32" width="32" height="20" rx="4" fill="{s}" fill-opacity="0.16" stroke="{s}" stroke-width="1.2"/>
    <line x1="336" y1="59" x2="366" y2="59" stroke="{p}" stroke-width="2" stroke-linecap="round"/>
    <line x1="336" y1="67" x2="358" y2="67" stroke="{track}" stroke-width="2" stroke-linecap="round"/>"""
    return css, art


def render_project_card(
    *,
    slug: str,
    title: str,
    eyebrow: str,
    badge_accent: str,
    desc_lines: tuple[str, str, str],
    pills: list[str],
    mode: str,
) -> str:
    t = PALETTES[mode]
    accent = t[badge_accent]
    extra_css, motif_art = _card_motif(slug, t)
    pill_svg = render_pills(pills, t, start_x=20.0, y=148.0, gap=6.0, max_right=372.0)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="412" height="184" viewBox="0 0 412 184" fill="none" role="img" aria-label="{xml_text(title)} — {xml_text(eyebrow)}">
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

    <!-- Eyebrow -->
    <circle cx="24" cy="27" r="3" fill="{accent}"/>
    <text x="33" y="30" class="mono" font-size="9.5" font-weight="600" letter-spacing="0.9" fill="{accent}">{xml_text(eyebrow)}</text>

    <!-- Title -->
    <text x="20" y="61" class="sans" font-size="22" font-weight="700" letter-spacing="-0.3" fill="{t["text"]}">{xml_text(title)}</text>

    <!-- Bespoke Visual Motif -->
{motif_art}

    <!-- Description -->
    <text x="20" y="95" class="sans" font-size="11.6" fill="{t["subtext"]}">{xml_text(desc_lines[0])}</text>
    <text x="20" y="112" class="sans" font-size="11.6" fill="{t["subtext"]}">{xml_text(desc_lines[1])}</text>
    <text x="20" y="129" class="sans" font-size="11.6" fill="{t["subtext"]}">{xml_text(desc_lines[2])}</text>

    <!-- Tech Pills -->
{pill_svg}

    <!-- Corner Link Arrow -->
    <text x="392" y="163" text-anchor="end" class="sans" font-size="14" font-weight="600" fill="{t["primary"]}" fill-opacity="{t["arrow_op"]}">&#8599;</text>
  </g>

  <rect x="0.5" y="0.5" width="411" height="183" rx="13" stroke="{t["border"]}" stroke-width="1"/>
</svg>
"""


def render_footer_svg(mode: str) -> str:
    t = PALETTES[mode]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="58" viewBox="0 0 900 58" fill="none" role="img" aria-label="Footer divider">
  <defs>
    <linearGradient id="waveLine_{mode}" x1="0" y1="0" x2="900" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["primary"]}" stop-opacity="0"/>
      <stop offset="28%" stop-color="{t["primary"]}" stop-opacity="0.55"/>
      <stop offset="50%" stop-color="{t["tertiary"]}" stop-opacity="0.65"/>
      <stop offset="72%" stop-color="{t["secondary"]}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{t["secondary"]}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="shimmer_{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["primary"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["primary"]}" stop-opacity="1"/>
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
  <path d="M 20 18 Q 225 4 450 18 T 880 18" stroke="url(#waveLine_{mode})" stroke-width="1.4" fill="none"/>
  <path class="pulse" d="M 20 18 Q 225 4 450 18 T 880 18" stroke="url(#shimmer_{mode})" stroke-width="2.2" stroke-linecap="round" fill="none"/>
  <text x="450" y="44" text-anchor="middle" class="mono" font-size="11" letter-spacing="0.4" fill="{t["muted"]}">Engineered for clean systems, automation &amp; reliable full-stack delivery.</text>
</svg>
"""


CARDS = [
    {
        "slug": "rahpdf",
        "title": "rahpdf",
        "eyebrow": "FLAGSHIP · PDF ENGINE",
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
        "eyebrow": "MULTI-BRANCH · FINTECH",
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
        "eyebrow": "REAL-TIME · BROWSER CDP",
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
        "eyebrow": "AUTOMATION · PIPELINE",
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
        "eyebrow": "MOBILE · CROSS-PLATFORM",
        "badge_accent": "secondary",
        "desc_lines": (
            "Cross-platform mobile recipe discovery app",
            "built with Flutter, Firebase integration,",
            "and Google Sign-In authentication flow.",
        ),
        "pills": ["Flutter", "Dart", "Firebase", "OAuth"],
    },
]


def main() -> None:
    assets_dir = REPO_ROOT / "assets"
    cards_dir = assets_dir / "cards"
    cards_dir.mkdir(parents=True, exist_ok=True)

    for mode in ("dark", "light"):
        (assets_dir / f"hero-{mode}.svg").write_text(render_hero_svg(mode), encoding="utf-8")
        (assets_dir / f"footer-{mode}.svg").write_text(render_footer_svg(mode), encoding="utf-8")
        for card in CARDS:
            svg = render_project_card(**card, mode=mode)
            (cards_dir / f"{card['slug']}-{mode}.svg").write_text(svg, encoding="utf-8")

    print("Generated hero, footer, and 5 project card SVG pairs (14 SVGs).")


if __name__ == "__main__":
    main()
