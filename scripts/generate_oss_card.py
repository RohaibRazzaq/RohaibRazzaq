#!/usr/bin/env python3
"""
Generate dual-theme Open Source Showcase SVG cards and refresh README Quick Links
from live PUBLIC upstream pull requests authored by RohaibRazzaq.

Privacy guarantee:
  Queries strictly with `is:public -user:<username>`, so private repositories
  are never fetched, counted, logged, or rendered.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.palette import PALETTES, render_pills, xml_text

USERNAME = "RohaibRazzaq"

PRETTY_NAMES: dict[str, str] = {
    "corvus": "Corvus",
    "backlot": "Backlot",
    "go-magnetar": "go-magnetar",
    "glide": "Glide",
}

GRAPHQL_QUERY = """
query($q: String!, $cursor: String) {
  search(query: $q, type: ISSUE, first: 100, after: $cursor) {
    pageInfo {
      hasNextPage
      endCursor
    }
    nodes {
      ... on PullRequest {
        state
        url
        title
        mergedAt
        updatedAt
        repository {
          name
          nameWithOwner
          stargazerCount
          isPrivate
        }
      }
    }
  }
}
"""


def get_token() -> str:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("METRICS_TOKEN")
    if token and token.strip():
        return token.strip()
    out = subprocess.check_output(["gh", "auth", "token"], text=True).strip()
    if not out:
        raise RuntimeError("No GitHub token found via env or gh CLI.")
    return out


def pretty_repo_name(name: str) -> str:
    return PRETTY_NAMES.get(name.lower(), name)


def fetch_public_oss_prs(token: str) -> tuple[list[dict], list[dict]]:
    merged: list[dict] = []
    opened: list[dict] = []
    cursor: str | None = None
    search_q = f"type:pr author:{USERNAME} -user:{USERNAME} is:public"

    while True:
        payload = json.dumps(
            {"query": GRAPHQL_QUERY, "variables": {"q": search_q, "cursor": cursor}}
        ).encode("utf-8")
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "rohaib-profile-oss-card",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        if "errors" in data:
            raise RuntimeError(f"GitHub GraphQL error: {data['errors']}")

        conn = data["data"]["search"]
        for node in conn["nodes"]:
            if not node or "repository" not in node:
                continue
            repo = node["repository"]
            if repo.get("isPrivate"):
                continue
            if repo["nameWithOwner"].lower().startswith(f"{USERNAME.lower()}/"):
                continue
            item = {
                "repo": repo["name"],
                "display": pretty_repo_name(repo["name"]),
                "full": repo["nameWithOwner"],
                "stars": int(repo.get("stargazerCount") or 0),
                "url": node["url"],
                "state": node["state"],
                "updatedAt": node.get("updatedAt") or "",
            }
            if node["state"] == "MERGED":
                merged.append(item)
            elif node["state"] == "OPEN":
                opened.append(item)

        if not conn["pageInfo"]["hasNextPage"]:
            break
        cursor = conn["pageInfo"]["endCursor"]

    merged.sort(key=lambda x: (-x["stars"], x["url"]))
    opened.sort(key=lambda x: (-x["stars"], x["url"]))
    return merged, opened


def unique_repos(items: list[dict], exclude: set[str] | None = None) -> list[dict]:
    seen: set[str] = set(exclude or ())
    out: list[dict] = []
    for item in items:
        key = item["full"].lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(item)
    return out


def wrap_three_lines(text: str, max_len: int = 49) -> tuple[str, str, str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for word in words:
        cand = f"{cur} {word}".strip()
        if len(cand) <= max_len:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)

    if len(lines) <= 3:
        while len(lines) < 3:
            lines.append("")
        return lines[0], lines[1], lines[2]

    third = lines[2]
    while len(third) > max_len - 8 and " " in third:
        third = third.rsplit(" ", 1)[0].rstrip(",;.")
    third = f"{third.rstrip(',;.')} & more."
    return lines[0], lines[1], third


def build_summary(merged: list[dict], opened: list[dict]) -> tuple[str, tuple[str, str, str], list[str]]:
    merged_repos = unique_repos(merged)
    opened_repos = unique_repos(opened, exclude={r["full"].lower() for r in merged_repos})

    if not merged and not opened:
        badge = "ACTIVE CONTRIBUTOR"
        lines = (
            "Open-source fixes engineered across Go, Python",
            "& TypeScript tooling — PRs & forked branches",
            "auto-synced daily via GitHub Actions.",
        )
        pills = ["Go", "Python", "Next.js", "Open Source"]
        return badge, lines, pills

    parts: list[str] = []
    if merged:
        parts.append(f"{len(merged)} MERGED")
    if opened:
        parts.append(f"{len(opened)} OPEN")
    badge = " · ".join(parts)

    if merged_repos:
        top_names = ", ".join(r["display"] for r in merged_repos[:4])
        if len(merged_repos) > 4:
            top_names += f" (+{len(merged_repos) - 4})"
        sentence = f"Merged upstream PRs in {top_names}."
        if opened_repos:
            act_names = ", ".join(r["display"] for r in opened_repos[:3])
            if len(opened_repos) > 3:
                act_names += f" (+{len(opened_repos) - 3})"
            sentence += f" Active PRs in {act_names}."
    else:
        act_names = ", ".join(r["display"] for r in opened_repos[:4])
        if len(opened_repos) > 4:
            act_names += f" (+{len(opened_repos) - 4})"
        sentence = f"Active upstream PRs in {act_names} across Go, Python & TypeScript."

    lines = wrap_three_lines(sentence)
    pills = ["Go", "Python", "TypeScript", "Upstream PRs"]
    return badge, lines, pills


def render_oss_svg(merged: list[dict], opened: list[dict], mode: str) -> str:
    t = PALETTES[mode]
    badge, lines, pills = build_summary(merged, opened)
    pill_svg = render_pills(pills, t, start_x=20.0, y=148.0, gap=6.0, max_right=372.0)

    badge_w = max(116, len(badge) * 6 + 22)
    badge_x = 392 - badge_w
    badge_cx = badge_x + badge_w / 2.0

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="412" height="184" viewBox="0 0 412 184" fill="none" role="img" aria-label="Open Source Contributions — {xml_text(badge)}">
  <defs>
    <linearGradient id="bg_oss_{mode}" x1="0" y1="0" x2="412" y2="184" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["bg0"]}"/>
      <stop offset="100%" stop-color="{t["bg2"]}"/>
    </linearGradient>
    <radialGradient id="glow_oss_{mode}" cx="86%" cy="22%" r="55%">
      <stop offset="0%" stop-color="{t["secondary"]}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{t["bg0"]}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="clip_oss_{mode}">
      <rect x="0.5" y="0.5" width="411" height="183" rx="13"/>
    </clipPath>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      .oss-flow {{ stroke-dasharray: 12 40; animation: ossFlow 3.4s linear infinite; }}
      .oss-node {{ animation: ossPulse 2.8s ease-in-out infinite; }}
      @keyframes ossFlow {{
        from {{ stroke-dashoffset: 52; }}
        to {{ stroke-dashoffset: 0; }}
      }}
      @keyframes ossPulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.45; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .oss-flow, .oss-node {{ animation: none; }}
      }}
    </style>
  </defs>

  <g clip-path="url(#clip_oss_{mode})">
    <rect x="0.5" y="0.5" width="411" height="183" rx="13" fill="url(#bg_oss_{mode})"/>
    <rect x="0" y="0" width="412" height="184" fill="url(#glow_oss_{mode})"/>

    <circle cx="24" cy="27" r="3" fill="{t["secondary"]}"/>
    <text x="33" y="30" class="mono" font-size="9.5" font-weight="600" letter-spacing="0.9" fill="{t["secondary"]}">OPEN SOURCE · UPSTREAM PRS</text>

    <rect x="{badge_x}" y="17" width="{badge_w}" height="19" rx="9.5" fill="{t["secondary"]}" fill-opacity="{t["badge_bg_op"]}" stroke="{t["secondary"]}" stroke-opacity="{t["badge_stroke_op"]}" stroke-width="1"/>
    <text x="{badge_cx:.1f}" y="29.5" text-anchor="middle" class="mono" font-size="8.7" font-weight="600" letter-spacing="0.5" fill="{t["secondary"]}">{xml_text(badge)}</text>

    <text x="20" y="61" class="sans" font-size="22" font-weight="700" letter-spacing="-0.3" fill="{t["text"]}">Open Source PRs</text>

    <!-- Animated Git Merge Motif -->
    <line x1="340" y1="44" x2="340" y2="74" stroke="{t["primary"]}" stroke-opacity="0.35" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M 372 48 Q 372 64 340 66" stroke="{t["secondary"]}" stroke-opacity="0.35" stroke-width="1.8" fill="none"/>
    <path class="oss-flow" d="M 372 48 Q 372 64 340 66" stroke="{t["secondary"]}" stroke-width="2" fill="none" stroke-linecap="round"/>
    <circle cx="340" cy="44" r="4" fill="{t["node_fill"]}" stroke="{t["primary"]}" stroke-width="1.8"/>
    <circle class="oss-node" cx="372" cy="48" r="4" fill="{t["node_fill"]}" stroke="{t["secondary"]}" stroke-width="1.8"/>
    <circle cx="340" cy="70" r="4.5" fill="{t["node_fill"]}" stroke="{t["primary"]}" stroke-width="1.8"/>

    <text x="20" y="95" class="sans" font-size="11.6" fill="{t["subtext"]}">{xml_text(lines[0])}</text>
    <text x="20" y="112" class="sans" font-size="11.6" fill="{t["subtext"]}">{xml_text(lines[1])}</text>
    <text x="20" y="129" class="sans" font-size="11.6" fill="{t["subtext"]}">{xml_text(lines[2])}</text>

{pill_svg}

    <text x="392" y="163" text-anchor="end" class="sans" font-size="14" font-weight="600" fill="{t["primary"]}" fill-opacity="{t["arrow_op"]}">&#8599;</text>
  </g>

  <rect x="0.5" y="0.5" width="411" height="183" rx="13" stroke="{t["border"]}" stroke-width="1"/>
</svg>
"""


def update_readme_links(readme_path: Path, merged: list[dict], opened: list[dict]) -> bool:
    if not readme_path.exists():
        return False
    text = readme_path.read_text(encoding="utf-8")

    merged_repos = unique_repos(merged)
    opened_repos = unique_repos(opened, exclude={r["full"].lower() for r in merged_repos})

    segments: list[str] = []
    if merged_repos:
        links = ", ".join(
            f'<a href="{xml_text(r["url"])}"><b>{xml_text(r["display"])}</b></a>'
            for r in merged_repos[:5]
        )
        if len(merged_repos) > 5:
            more = len(merged_repos) - 5
            links += (
                f', <a href="https://github.com/pulls?q=is%3Apr+is%3Amerged+author%3A{USERNAME}+-user%3A{USERNAME}">'
                f"+{more} more</a>"
            )
        segments.append(f"<b>Merged:</b> {links}")

    if opened_repos:
        links = ", ".join(
            f'<a href="{xml_text(r["url"])}">{xml_text(r["display"])}</a>'
            for r in opened_repos[:5]
        )
        if len(opened_repos) > 5:
            more = len(opened_repos) - 5
            links += (
                f' (<a href="https://github.com/pulls?q=is%3Apr+is%3Aopen+author%3A{USERNAME}+-user%3A{USERNAME}">'
                f"+{more} more</a>)"
            )
        segments.append(f"<b>Active PRs:</b> {links}")

    if not segments:
        segments.append(
            f'<a href="https://github.com/pulls?q=is%3Apr+author%3A{USERNAME}+-user%3A{USERNAME}">'
            "All Public Upstream PRs</a>"
        )

    replacement = "<!-- OSS_LINKS_START -->\n    " + " · ".join(segments) + "\n    <!-- OSS_LINKS_END -->"
    updated, count = re.subn(
        r"<!-- OSS_LINKS_START -->[\s\S]*?<!-- OSS_LINKS_END -->",
        replacement,
        text,
    )
    if count and updated != text:
        readme_path.write_text(updated, encoding="utf-8")
        return True
    return False


def main() -> None:
    cards_dir = REPO_ROOT / "assets" / "cards"
    cards_dir.mkdir(parents=True, exist_ok=True)

    token = get_token()
    merged, opened = fetch_public_oss_prs(token)

    for mode in ("dark", "light"):
        (cards_dir / f"oss-{mode}.svg").write_text(
            render_oss_svg(merged, opened, mode), encoding="utf-8"
        )

    readme_changed = update_readme_links(REPO_ROOT / "README.md", merged, opened)
    print(
        f"Generated OSS dark & light cards ({len(merged)} merged, {len(opened)} open; README updated={readme_changed})."
    )


if __name__ == "__main__":
    main()
