#!/usr/bin/env python3
"""Generate dual-theme Top Languages donut + bar chart SVGs across RohaibRazzaq repositories."""

from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.palette import LANG_COLORS, PALETTES, xml_text

USERNAME = "RohaibRazzaq"

GRAPHQL_QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    repositories(first: 100, after: $cursor, privacy: PUBLIC, isFork: false, ownerAffiliations: OWNER) {
      pageInfo {
        hasNextPage
        endCursor
      }
      nodes {
        name
        isPrivate
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
            }
          }
        }
      }
    }
  }
}
"""

ALL_REPOS_GRAPHQL_QUERY = """
query($cursor: String) {
  viewer {
    repositories(first: 100, after: $cursor, isFork: false, ownerAffiliations: OWNER) {
      pageInfo {
        hasNextPage
        endCursor
      }
      nodes {
        name
        isPrivate
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
            }
          }
        }
      }
    }
  }
}
"""


def get_token() -> str:
    """Return a GitHub API token from environment variables or local gh CLI."""
    for env_name in ("PROFILE_STATS_TOKEN", "GITHUB_TOKEN", "METRICS_TOKEN"):
        token = os.environ.get(env_name)
        if token and token.strip():
            return token.strip()
    out = subprocess.check_output(["gh", "auth", "token"], text=True).strip()
    if not out:
        raise RuntimeError("No GitHub token found via env or gh CLI.")
    return out


def post_graphql(
    token: str,
    query: str,
    variables: dict | None = None,
    *,
    user_agent: str = "rohaib-profile-top-langs",
) -> dict:
    """Execute a GitHub GraphQL query and return its parsed data payload."""
    payload = json.dumps({"query": query, "variables": variables or {}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": user_agent,
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    if "errors" in data:
        raise RuntimeError(f"GitHub GraphQL error: {data['errors']}")

    return data["data"]


def compute_shares(lang_bytes: dict[str, int]) -> list[tuple[str, float]]:
    total = sum(v for v in lang_bytes.values() if v > 0)
    if total <= 0:
        return [("No data", 100.0)]

    ordered = sorted(((k, v) for k, v in lang_bytes.items() if v > 0), key=lambda kv: -kv[1])
    if len(ordered) <= 5:
        return [(name, (size / total) * 100.0) for name, size in ordered]

    top_five = ordered[:5]
    other_bytes = sum(size for _, size in ordered[5:])
    shares = [(name, (size / total) * 100.0) for name, size in top_five]
    if other_bytes > 0:
        shares.append(("Other", (other_bytes / total) * 100.0))
    return shares


def fetch_language_totals(
    token: str, *, include_private: bool = False
) -> tuple[list[tuple[str, float]], int]:
    """Fetch language byte totals across owned repositories."""
    lang_bytes: dict[str, int] = {}
    repo_count = 0
    cursor: str | None = None

    while True:
        if include_private:
            data = post_graphql(token, ALL_REPOS_GRAPHQL_QUERY, {"cursor": cursor})
            conn = data["viewer"]["repositories"]
        else:
            data = post_graphql(token, GRAPHQL_QUERY, {"login": USERNAME, "cursor": cursor})
            conn = data["user"]["repositories"]

        for repo in conn["nodes"]:
            if not repo:
                continue
            if not include_private and repo.get("isPrivate"):
                continue
            # Exclude the profile README repo itself so SVG generators do not distort code shares.
            if str(repo.get("name", "")).lower() == USERNAME.lower():
                continue
            repo_count += 1
            for edge in repo["languages"]["edges"]:
                name = edge["node"]["name"]
                lang_bytes[name] = lang_bytes.get(name, 0) + int(edge["size"])

        if not conn["pageInfo"]["hasNextPage"]:
            break
        cursor = conn["pageInfo"]["endCursor"]

    return compute_shares(lang_bytes), repo_count


def render_top_langs_svg(
    shares: list[tuple[str, float]],
    repo_count: int,
    mode: str,
    *,
    include_private: bool = False,
) -> str:
    """Render a dual-theme Top Languages donut and bar chart SVG."""
    t = PALETTES[mode]
    colors = LANG_COLORS[mode]

    scope_label = "ALL REPOS" if include_private else "PUBLIC REPOS"
    pill_x, pill_w = (246, 76) if include_private else (234, 88)
    pill_cx = pill_x + pill_w / 2.0
    aria_scope = (
        "Top Languages across public and private repositories"
        if include_private
        else "Top Languages across public repositories"
    )

    cx, cy, r = 264.0, 118.0, 46.0
    circ = 2.0 * math.pi * r
    ring_sum = sum(pct for _, pct in shares) or 100.0
    top_pct = max(shares[0][1], 0.01)

    donut_segments: list[str] = []
    cum_len = 0.0
    for idx, (lang, pct) in enumerate(shares):
        raw_len = (pct / ring_sum) * circ
        gap = 2.6 if len(shares) > 1 else 0.0
        seg_len = max(2.5, raw_len - gap)
        col = colors.get(lang, colors["Other"])
        offset = -cum_len
        delay = 0.12 + idx * 0.1
        donut_segments.append(
            f'  <circle class="seg seg-{idx}" cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" '
            f'fill="none" stroke="{col}" stroke-width="13" stroke-linecap="butt" '
            f'stroke-dasharray="{seg_len:.2f} {circ:.2f}" '
            f'stroke-dashoffset="{offset:.2f}" '
            f'transform="rotate(-90 {cx:.0f} {cy:.0f})" '
            f'style="animation-delay:{delay:.2f}s"/>'
        )
        cum_len += raw_len

    rows: list[str] = []
    start_y = 66
    step_y = 22
    bar_max = 150.0
    for idx, (lang, pct) in enumerate(shares):
        y = start_y + idx * step_y
        col = colors.get(lang, colors["Other"])
        bar_w = max(4.0, (pct / top_pct) * bar_max)
        delay = 0.08 + idx * 0.07
        rows.append(
            f'  <g class="row" style="animation-delay:{delay:.2f}s">'
            f'<circle cx="24" cy="{y - 3.5:.1f}" r="3.6" fill="{col}"/>'
            f'<text x="34" y="{y}" class="sans" font-size="11.5" font-weight="500" fill="{t["text"]}">{xml_text(lang)}</text>'
            f'<text x="184" y="{y}" text-anchor="end" class="mono" font-size="10.5" fill="{t["muted"]}">{pct:.1f}%</text>'
            f'<rect x="34" y="{y + 4.5:.1f}" width="{bar_max:.0f}" height="2.6" rx="1.3" fill="{t["track"]}"/>'
            f'<rect class="bar" x="34" y="{y + 4.5:.1f}" width="{bar_w:.1f}" height="2.6" rx="1.3" fill="{col}" style="animation-delay:{delay + 0.15:.2f}s"/>'
            f"</g>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="340" height="200" viewBox="0 0 340 200" fill="none" role="img" aria-label="{aria_scope}">
  <defs>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      .row {{ animation: fadeIn 0.45s ease-out both; }}
      .bar {{ transform-box: fill-box; transform-origin: left center; animation: growX 0.7s cubic-bezier(0.22, 1, 0.36, 1) both; }}
      .seg {{ animation: popIn 0.55s ease-out both; }}
      .center-stat {{ animation: fadeIn 0.65s ease-out 0.45s both; }}
      @keyframes fadeIn {{
        from {{ opacity: 0; transform: translateY(3px); }}
        to {{ opacity: 1; transform: translateY(0); }}
      }}
      @keyframes growX {{
        from {{ transform: scaleX(0); }}
        to {{ transform: scaleX(1); }}
      }}
      @keyframes popIn {{
        from {{ opacity: 0; }}
        to {{ opacity: 1; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .row, .bar, .seg, .center-stat {{ animation: none; }}
      }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="339" height="199" rx="10" fill="{t["bg0"]}" stroke="{t["border"]}" stroke-width="1"/>

  <text x="20" y="31" class="sans" font-size="15.5" font-weight="600" fill="{t["primary"]}">Top Languages</text>
  <rect x="{pill_x}" y="16" width="{pill_w}" height="20" rx="10" fill="{t["pill_bg"]}" stroke="{t["pill_stroke"]}" stroke-width="1"/>
  <text x="{pill_cx:.1f}" y="29.5" text-anchor="middle" class="mono" font-size="8.7" font-weight="600" letter-spacing="0.5" fill="{t["muted"]}">{scope_label}</text>

{chr(10).join(rows)}

  <circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="none" stroke="{t["track"]}" stroke-width="13"/>
{chr(10).join(donut_segments)}

  <g class="center-stat">
    <text x="{cx:.0f}" y="{cy + 2:.0f}" text-anchor="middle" class="sans" font-size="20" font-weight="700" fill="{t["text"]}">{repo_count}</text>
    <text x="{cx:.0f}" y="{cy + 16:.0f}" text-anchor="middle" class="mono" font-size="8.5" font-weight="600" letter-spacing="0.9" fill="{t["muted"]}">REPOS</text>
  </g>
</svg>
"""


def generate_top_langs_svgs(
    token: str,
    *,
    include_private: bool = False,
    assets_dir: Path | None = None,
) -> tuple[list[tuple[str, float]], int]:
    """Fetch language totals and write top-langs dark & light SVGs."""
    target_dir = assets_dir or (REPO_ROOT / "assets")
    target_dir.mkdir(parents=True, exist_ok=True)

    shares, repo_count = fetch_language_totals(token, include_private=include_private)
    for mode in ("dark", "light"):
        (target_dir / f"top-langs-{mode}.svg").write_text(
            render_top_langs_svg(shares, repo_count, mode, include_private=include_private),
            encoding="utf-8",
        )
    return shares, repo_count


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Top Languages dark & light SVGs.")
    parser.add_argument(
        "--include-private",
        action="store_true",
        help="Include private owned non-fork repositories via viewer GraphQL query.",
    )
    args = parser.parse_args()

    include_private = args.include_private or bool(os.environ.get("PROFILE_STATS_TOKEN", "").strip())
    token = get_token()
    shares, repo_count = generate_top_langs_svgs(token, include_private=include_private)

    summary = ", ".join(f"{lang} {pct:.1f}%" for lang, pct in shares)
    scope = "all" if include_private else "public"
    print(f"Generated top-langs dark & light SVGs ({repo_count} {scope} repos): {summary}")


if __name__ == "__main__":
    main()
