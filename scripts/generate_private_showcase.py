#!/usr/bin/env python3
"""
Generate dual-theme Tokyo Night Bento SVGs for:
1. Priority #1 Private & Production Systems cards (live commit counts).
2. Priority #2 Open-Source Contribution cards (live upstream star counts).
3. Combined Public + Private Engineering Overview card.
4. All-repo Top Languages chart (via generate_top_langs).
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.generate_profile_svgs import render_cyberpunk_backdrop
from scripts.generate_top_langs import generate_top_langs_svgs, get_token, post_graphql
from scripts.palette import (
    PALETTES,
    render_arrow_glyph,
    render_lock_glyph,
    render_pills,
    render_star_glyph,
    xml_text,
)

USERNAME = "RohaibRazzaq"

PRIVATE_CARDS = [
    {
        "slug": "priv-getting-backlinks",
        "repo": "RohaibRazzaq/getting-backlinks",
        "title": "getting-backlinks",
        "width": 496,
        "height": 196,
        "short_badge": False,
        "badge_accent": "pink",
        "desc_lines": (
            "Multi-property outreach & lead-mining engine",
            "with CSV/Drive campaigns, ContactOut, Upwork",
            "& GitHub lead mining, AI copy & reply inbox.",
        ),
        "pills": ["Python", "TypeScript", "PL/pgSQL", "Outreach", "AI Copy"],
    },
    {
        "slug": "priv-bgt-prismcart",
        "repo": "RohaibRazzaq/BGT-PrismCart",
        "title": "BGT-PrismCart",
        "width": 308,
        "height": 196,
        "short_badge": True,
        "badge_accent": "secondary",
        "desc_lines": (
            "Flutter & Firebase retail app",
            "with admin console & E-Robo",
            "AI assistant + Urdu voice.",
        ),
        "pills": ["Flutter", "Dart", "Firebase"],
    },
]

PRIVATE_DRAWER_CARDS = [
    {
        "slug": "priv-saferweb-automation",
        "repo": "RohaibRazzaq/SaferWeb-Automation",
        "title": "SaferWeb-Automation",
        "badge_accent": "tertiary",
        "desc_lines": (
            "Windows desktop campaign dashboard built for",
            "sequential FMCSA SAFER company snapshot",
            "lookups across configurable MC number ranges.",
        ),
        "pills": ["Python", "TypeScript", "Desktop", "FMCSA"],
    },
    {
        "slug": "priv-relay-ai-browser",
        "repo": "RohaibRazzaq/relay-Ai-automation-browser",
        "title": "relay-Ai-automation-browser",
        "badge_accent": "primary",
        "desc_lines": (
            "Unified async API gateway bridging web AI",
            "models (ChatGPT, Claude, Gemini, Grok, Kimi)",
            "with dynamic model selection & file uploads.",
        ),
        "pills": ["Python", "Async API", "Browser", "LLMs"],
    },
]

OSS_CONTRIB_CARDS = [
    {
        "slug": "oss-agent-security",
        "repo": "solongate/agent-security",
        "title": "agent-security",
        "lang": "GO",
        "width": 448,
        "height": 172,
        "badge_accent": "primary",
        "desc_lines": (
            "Local-first security gateway for AI coding",
            "agents. Extracted concurrency-safe atomic",
            "tui.NextToken() across live, audit & panels.",
        ),
        "pills": ["Go", "Security", "TUI", "Atomic Fix"],
    },
    {
        "slug": "oss-hookdeck-cli",
        "repo": "hookdeck/hookdeck-cli",
        "title": "hookdeck-cli",
        "lang": "GO",
        "width": 356,
        "height": 172,
        "badge_accent": "secondary",
        "desc_lines": (
            "Webhook & Event Gateway CLI. Refactored",
            "JSON response handling across 21 files",
            "and fixed unchecked session errors.",
        ),
        "pills": ["Go", "CLI", "Webhooks"],
    },
    {
        "slug": "oss-corvus",
        "repo": "corvus-gateway/corvus",
        "title": "corvus",
        "lang": "GO",
        "width": 356,
        "height": 172,
        "badge_accent": "tertiary",
        "desc_lines": (
            "Self-hosted reverse proxy & WAF. Added",
            "strict SAN/IPv6 host validation & slog",
            "warnings for CORVUS_ADMIN_HOSTS.",
        ),
        "pills": ["Go", "WAF", "Proxy", "TLS"],
    },
    {
        "slug": "oss-glide",
        "repo": "SrivarsanK/Glide",
        "title": "Glide",
        "lang": "TS",
        "width": 448,
        "height": 172,
        "badge_accent": "green",
        "desc_lines": (
            "Local visual editor & 18-tool MCP server for",
            "Vite & Next.js. Extended setup verifier for",
            "Next.js, Astro, Node >=22.22 & .gitignore.",
        ),
        "pills": ["TypeScript", "Next.js", "MCP", "Vitest"],
    },
    {
        "slug": "oss-backlot",
        "repo": "brekkylab/backlot",
        "title": "backlot",
        "lang": "PYTHON",
        "width": 412,
        "height": 172,
        "badge_accent": "primary",
        "desc_lines": (
            "Enterprise SaaS API emulator. Implemented",
            "Confluence comment content/{id} routing,",
            "parent-title naming & ACL checks.",
        ),
        "pills": ["Python", "FastAPI", "ACL", "pytest"],
    },
    {
        "slug": "oss-go-magnetar",
        "repo": "wmentor/go-magnetar",
        "title": "go-magnetar",
        "lang": "GO",
        "width": 412,
        "height": 172,
        "badge_accent": "pink",
        "desc_lines": (
            "Multi-agent AI dev binary. Hardened",
            "IsSafePath against '..' parent traversal,",
            "Windows paths & escaping symlinks.",
        ),
        "pills": ["Go", "Security", "Symlinks"],
    },
]

VIEWER_SUMMARY_QUERY = """
query {
  viewer {
    id
    login
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
      }
    }
  }
}
"""

OWNED_REPOS_QUERY = """
query($cursor: String) {
  viewer {
    repositories(first: 100, after: $cursor, ownerAffiliations: [OWNER], isFork: false) {
      pageInfo {
        hasNextPage
        endCursor
      }
      nodes {
        nameWithOwner
        isPrivate
        owner { login }
        defaultBranchRef {
          name
          target {
            ... on Commit {
              history(first: 100) {
                totalCount
                pageInfo {
                  hasNextPage
                  endCursor
                }
                nodes {
                  oid
                }
              }
            }
          }
        }
      }
    }
  }
}
"""

COLLAB_REPOS_QUERY = """
query($cursor: String, $authorId: ID!) {
  viewer {
    repositories(first: 100, after: $cursor, ownerAffiliations: [COLLABORATOR, ORGANIZATION_MEMBER], isFork: false) {
      pageInfo {
        hasNextPage
        endCursor
      }
      nodes {
        nameWithOwner
        isPrivate
        owner { login }
        defaultBranchRef {
          name
          target {
            ... on Commit {
              history(first: 100, author: { id: $authorId }) {
                totalCount
                pageInfo {
                  hasNextPage
                  endCursor
                }
                nodes {
                  oid
                }
              }
            }
          }
        }
      }
    }
  }
}
"""

REPO_HISTORY_PAGE_QUERY = """
query($owner: String!, $name: String!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    defaultBranchRef {
      target {
        ... on Commit {
          history(first: 100, after: $cursor) {
            pageInfo {
              hasNextPage
              endCursor
            }
            nodes {
              oid
            }
          }
        }
      }
    }
  }
}
"""

REPO_HISTORY_AUTHOR_PAGE_QUERY = """
query($owner: String!, $name: String!, $cursor: String, $authorId: ID!) {
  repository(owner: $owner, name: $name) {
    defaultBranchRef {
      target {
        ... on Commit {
          history(first: 100, after: $cursor, author: { id: $authorId }) {
            pageInfo {
              hasNextPage
              endCursor
            }
            nodes {
              oid
            }
          }
        }
      }
    }
  }
}
"""


def _collect_repo_oids(
    token: str,
    repo_node: dict,
    *,
    author_id: str | None = None,
    max_pages: int = 50,
) -> tuple[int, list[str]]:
    """Extract total commit count and commit OIDs for a repository default branch."""
    ref = repo_node.get("defaultBranchRef")
    if not ref or not ref.get("target"):
        return 0, []

    history = ref["target"].get("history") or {}
    total_count = int(history.get("totalCount") or 0)
    oids = [n["oid"] for n in history.get("nodes", []) if n and n.get("oid")]

    page_info = history.get("pageInfo") or {}
    has_next = bool(page_info.get("hasNextPage"))
    cursor = page_info.get("endCursor")

    if not has_next or not cursor:
        return total_count, oids

    full_name = repo_node.get("nameWithOwner", "")
    if "/" not in full_name:
        return total_count, oids
    owner, name = full_name.split("/", 1)

    pages = 1
    while has_next and cursor and pages < max_pages:
        pages += 1
        if author_id:
            data = post_graphql(
                token,
                REPO_HISTORY_AUTHOR_PAGE_QUERY,
                {"owner": owner, "name": name, "cursor": cursor, "authorId": author_id},
                user_agent="rohaib-profile-private-showcase",
            )
        else:
            data = post_graphql(
                token,
                REPO_HISTORY_PAGE_QUERY,
                {"owner": owner, "name": name, "cursor": cursor},
                user_agent="rohaib-profile-private-showcase",
            )

        repo_data = data.get("repository") or {}
        next_ref = repo_data.get("defaultBranchRef") or {}
        next_history = (next_ref.get("target") or {}).get("history") or {}
        oids.extend(n["oid"] for n in next_history.get("nodes", []) if n and n.get("oid"))
        next_page = next_history.get("pageInfo") or {}
        has_next = bool(next_page.get("hasNextPage"))
        cursor = next_page.get("endCursor")

    return total_count, oids


def fetch_private_and_combined_stats(token: str) -> dict:
    """
    Fetch owned and collaborator repo stats, applying ownership rules:
    - Owned repos count total default-branch commits.
    - Collaborator/org repos count only commits authored by the viewer.
    - Combined commit totals deduplicate exact commit OIDs across mirrors.
    """
    summary_data = post_graphql(
        token,
        VIEWER_SUMMARY_QUERY,
        user_agent="rohaib-profile-private-showcase",
    )
    viewer = summary_data["viewer"]
    viewer_id = viewer["id"]
    viewer_login = (viewer.get("login") or USERNAME).lower()

    contrib = viewer.get("contributionsCollection") or {}
    yearly_total = int((contrib.get("contributionCalendar") or {}).get("totalContributions") or 0)
    yearly_private = int(contrib.get("restrictedContributionsCount") or 0)
    yearly_public = max(0, yearly_total - yearly_private)

    repo_commit_counts: dict[str, int] = {}
    seen_repos: set[str] = set()
    private_oids: set[str] = set()
    public_oids: set[str] = set()

    owned_private_repos = 0
    owned_public_repos = 0
    active_collab_private_repos = 0
    active_collab_public_repos = 0

    cursor: str | None = None
    while True:
        owned_data = post_graphql(
            token,
            OWNED_REPOS_QUERY,
            {"cursor": cursor},
            user_agent="rohaib-profile-private-showcase",
        )
        conn = owned_data["viewer"]["repositories"]
        for repo in conn.get("nodes", []):
            if not repo:
                continue
            key = repo["nameWithOwner"].lower()
            seen_repos.add(key)
            is_private = bool(repo.get("isPrivate"))
            if is_private:
                owned_private_repos += 1
            else:
                owned_public_repos += 1

            commit_count, oids = _collect_repo_oids(token, repo, author_id=None)
            repo_commit_counts[key] = commit_count
            target_set = private_oids if is_private else public_oids
            other_set = public_oids if is_private else private_oids
            for oid in oids:
                if oid not in other_set:
                    target_set.add(oid)

        page_info = conn.get("pageInfo") or {}
        if not page_info.get("hasNextPage"):
            break
        cursor = page_info.get("endCursor")

    cursor = None
    while True:
        collab_data = post_graphql(
            token,
            COLLAB_REPOS_QUERY,
            {"cursor": cursor, "authorId": viewer_id},
            user_agent="rohaib-profile-private-showcase",
        )
        conn = collab_data["viewer"]["repositories"]
        for repo in conn.get("nodes", []):
            if not repo:
                continue
            key = repo["nameWithOwner"].lower()
            if key in seen_repos:
                continue
            seen_repos.add(key)

            owner_login = ((repo.get("owner") or {}).get("login") or "").lower()
            is_owned = owner_login == viewer_login
            commit_count, oids = _collect_repo_oids(
                token, repo, author_id=None if is_owned else viewer_id
            )
            repo_commit_counts[key] = commit_count
            if commit_count <= 0:
                continue

            is_private = bool(repo.get("isPrivate"))
            if is_private:
                active_collab_private_repos += 1
            else:
                active_collab_public_repos += 1

            target_set = private_oids if is_private else public_oids
            other_set = public_oids if is_private else private_oids
            for oid in oids:
                if oid not in target_set and oid not in other_set:
                    target_set.add(oid)

        page_info = conn.get("pageInfo") or {}
        if not page_info.get("hasNextPage"):
            break
        cursor = page_info.get("endCursor")

    private_commits = len(private_oids)
    public_commits = len(public_oids)
    total_commits = private_commits + public_commits
    private_share_pct = round((private_commits / total_commits) * 100.0) if total_commits > 0 else 0

    total_private_repos = owned_private_repos + active_collab_private_repos
    total_public_repos = owned_public_repos + active_collab_public_repos
    total_repos = total_private_repos + total_public_repos

    return {
        "repo_commit_counts": repo_commit_counts,
        "private_commits": private_commits,
        "public_commits": public_commits,
        "total_commits": total_commits,
        "private_share_pct": private_share_pct,
        "yearly_total": yearly_total,
        "yearly_private": yearly_private,
        "yearly_public": yearly_public,
        "total_private_repos": total_private_repos,
        "total_public_repos": total_public_repos,
        "total_repos": total_repos,
        "updated_date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    }


def fetch_oss_star_counts(token: str, repos: list[str] | None = None) -> dict[str, int]:
    """Fetch live stargazer counts for contributed public open-source repositories."""
    target_repos = repos if repos is not None else [c["repo"] for c in OSS_CONTRIB_CARDS]
    clauses: list[str] = []
    for idx, full in enumerate(target_repos):
        if "/" not in full:
            continue
        owner, name = full.split("/", 1)
        clauses.append(
            f"r{idx}: repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) "
            f"{{ nameWithOwner stargazerCount }}"
        )
    if not clauses:
        return {}

    query = "query {\n  " + "\n  ".join(clauses) + "\n}"
    data = post_graphql(token, query, user_agent="rohaib-profile-oss-stars")
    stars: dict[str, int] = {}
    for node in data.values():
        if isinstance(node, dict) and node.get("nameWithOwner"):
            stars[node["nameWithOwner"].lower()] = int(node.get("stargazerCount") or 0)
    return stars


def _private_motif(slug: str, t: dict[str, str], width: int) -> tuple[str, str]:
    """Return subtle animation CSS and right-side geometric motif clear of copy."""
    p = t["primary"]
    s = t["secondary"]
    i = t["tertiary"]
    pk = t["pink"]
    fill = t["node_fill"]

    if slug == "priv-getting-backlinks" and width >= 460:
        # Wide flagship card centerpiece positioned in empty right pane (x=384..472, y=62..138)
        css = """
      .priv-flow { stroke-dasharray: 14 40; animation: privDash 3.2s linear infinite; }
      .priv-pulse { animation: privBeat 2.8s ease-in-out infinite; }
      @keyframes privDash {
        from { stroke-dashoffset: 54; }
        to { stroke-dashoffset: 0; }
      }
      @keyframes privBeat {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.42; }
      }
      @media (prefers-reduced-motion: reduce) {
        .priv-flow, .priv-pulse { animation: none; }
      }"""
        art = f"""
    <rect x="382" y="54" width="94" height="86" rx="10" fill="{t["surface"]}" fill-opacity="0.72" stroke="{t["border"]}" stroke-width="1"/>
    <path d="M 402 74 L 429 94 L 456 74" stroke="{pk}" stroke-opacity="0.36" stroke-width="1.5" fill="none"/>
    <path d="M 429 94 L 429 124" stroke="{s}" stroke-opacity="0.4" stroke-width="1.6"/>
    <path class="priv-flow" d="M 402 74 L 429 94 L 429 124" stroke="{pk}" stroke-width="2" fill="none" stroke-linecap="round"/>
    <circle cx="402" cy="74" r="4.5" fill="{fill}" stroke="{p}" stroke-width="1.7"/>
    <circle cx="456" cy="74" r="4.5" fill="{fill}" stroke="{i}" stroke-width="1.7"/>
    <circle class="priv-pulse" cx="429" cy="94" r="5.8" fill="{fill}" stroke="{pk}" stroke-width="1.9"/>
    <circle cx="429" cy="124" r="4.2" fill="{fill}" stroke="{s}" stroke-width="1.7"/>"""
        return css, art

    rx = width - 68
    css = """
      .priv-float { animation: privFloat 3.8s ease-in-out infinite; }
      @keyframes privFloat {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-2.5px); }
      }
      @media (prefers-reduced-motion: reduce) {
        .priv-float { animation: none; }
      }"""
    art = f"""
    <rect x="{rx}" y="42" width="48" height="28" rx="6" fill="{fill}" stroke="{t["border"]}" stroke-width="1.2"/>
    <g class="priv-float">
      <polygon points="{rx + 15},48 {rx + 23},53 {rx + 15},58 {rx + 7},53" fill="{s}" fill-opacity="0.24" stroke="{s}" stroke-width="1.3"/>
      <line x1="{rx + 28}" y1="51" x2="{rx + 41}" y2="51" stroke="{p}" stroke-width="1.8" stroke-linecap="round"/>
      <line x1="{rx + 28}" y1="58" x2="{rx + 37}" y2="58" stroke="{t["muted"]}" stroke-width="1.6" stroke-linecap="round"/>
    </g>"""
    return css, art


def _oss_motif(slug: str, t: dict[str, str], width: int, accent: str) -> tuple[str, str]:
    """Render subtle geometry for contributed OSS cards clear of text and pills."""
    fill = t["node_fill"]
    p = t["primary"]
    s = t["secondary"]
    if width >= 430:
        cx = width - 48
        cy = 84
        css = f"""
      .oss-ring {{ animation: ossRing 3.4s ease-in-out infinite; transform-origin: {cx}px {cy}px; }}
      @keyframes ossRing {{
        0%, 100% {{ opacity: 0.72; transform: scale(1); }}
        50% {{ opacity: 0.25; transform: scale(1.22); }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .oss-ring {{ animation: none; }}
      }}"""
        art = f"""
    <rect x="{width - 84}" y="52" width="66" height="64" rx="9" fill="{t["surface"]}" fill-opacity="0.68" stroke="{t["border"]}" stroke-width="1"/>
    <line x1="{cx - 18}" y1="{cy}" x2="{cx + 18}" y2="{cy}" stroke="{accent}" stroke-opacity="0.35" stroke-width="1.4"/>
    <line x1="{cx}" y1="{cy - 18}" x2="{cx}" y2="{cy + 18}" stroke="{p}" stroke-opacity="0.35" stroke-width="1.4"/>
    <circle class="oss-ring" cx="{cx}" cy="{cy}" r="14" stroke="{accent}" stroke-width="1.15" fill="none"/>
    <circle cx="{cx}" cy="{cy}" r="6" fill="{fill}" stroke="{accent}" stroke-width="1.9"/>
    <circle cx="{cx - 18}" cy="{cy}" r="3.2" fill="{fill}" stroke="{s}" stroke-width="1.4"/>
    <circle cx="{cx + 18}" cy="{cy}" r="3.2" fill="{fill}" stroke="{t["tertiary"]}" stroke-width="1.4"/>
    <circle cx="{cx}" cy="{cy - 18}" r="3.2" fill="{fill}" stroke="{p}" stroke-width="1.4"/>
    <circle cx="{cx}" cy="{cy + 18}" r="3.2" fill="{fill}" stroke="{t["green"]}" stroke-width="1.4"/>"""
        return css, art

    rx = width - 66
    css = """
      .oss-dot { animation: ossDot 2.8s ease-in-out infinite; }
      @keyframes ossDot {
        0%, 100% { opacity: 0.95; }
        50% { opacity: 0.38; }
      }
      @media (prefers-reduced-motion: reduce) {
        .oss-dot { animation: none; }
      }"""
    art = f"""
    <path d="M {rx} 46 L {rx + 18} 46 L {rx + 36} 58" stroke="{accent}" stroke-opacity="0.4" stroke-width="1.6" fill="none" stroke-linecap="round"/>
    <circle cx="{rx}" cy="46" r="3.2" fill="{fill}" stroke="{accent}" stroke-width="1.5"/>
    <circle class="oss-dot" cx="{rx + 18}" cy="46" r="3.6" fill="{fill}" stroke="{s}" stroke-width="1.6"/>
    <circle cx="{rx + 36}" cy="58" r="3.2" fill="{fill}" stroke="{p}" stroke-width="1.5"/>"""
    return css, art


def render_private_card(
    *,
    slug: str,
    title: str,
    badge_accent: str,
    desc_lines: tuple[str, str, str],
    pills: list[str],
    commits: int,
    mode: str,
    width: int = 412,
    height: int = 184,
    short_badge: bool = False,
    **_extra: object,
) -> str:
    """Render a dual-theme Tokyo Night private project Bento card without eyebrows."""
    t = PALETTES[mode]
    accent = t[badge_accent]
    extra_css, motif_art = _private_motif(slug, t, width)

    pill_y = height - 36
    max_right = float(width - 40)
    pill_svg = render_pills(pills, t, start_x=20.0, y=float(pill_y), gap=6.0, max_right=max_right)

    if commits == 1:
        badge_text = "1 COMMIT" if short_badge else "PRIVATE · 1 COMMIT"
    elif commits > 1:
        badge_text = f"{commits:,} COMMITS" if short_badge else f"PRIVATE · {commits:,} COMMITS"
    else:
        badge_text = "PRIVATE"

    min_w = 84.0 if (commits == 0 or short_badge) else 124.0
    badge_w = round(max(min_w, len(badge_text) * 5.8 + 28.0), 1)
    badge_x = round((width - 20.0) - badge_w, 1)
    badge_text_cx = round(badge_x + 19.0 + (badge_w - 21.0) / 2.0, 1)

    title_y = 54
    if len(title) <= 18:
        title_size = "21.5"
    elif len(title) <= 23:
        title_size = "19"
    else:
        title_size = "17"

    badge_lock_svg = render_lock_glyph(badge_x + 7.5, 20.2, accent, scale=0.82)
    corner_lock_svg = render_lock_glyph(float(width - 33), float(pill_y + 4), t["muted"], scale=1.05, opacity=0.75, show_keyhole=True)

    aria_label = f"{title} — PRIVATE · {commits} COMMITS" if commits > 0 else f"{title} — PRIVATE"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none" role="img" aria-label="{xml_text(aria_label)}">
  <defs>
    <linearGradient id="bg_{slug}_{mode}" x1="0" y1="0" x2="{width}" y2="{height}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["bg0"]}"/>
      <stop offset="100%" stop-color="{t["bg2"]}"/>
    </linearGradient>
    <radialGradient id="glow_{slug}_{mode}" cx="85%" cy="20%" r="58%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{t["bg0"]}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="clip_{slug}_{mode}">
      <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="13"/>
    </clipPath>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
{extra_css}
    </style>
  </defs>

  <g clip-path="url(#clip_{slug}_{mode})">
    <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="13" fill="url(#bg_{slug}_{mode})"/>
    <rect x="0" y="0" width="{width}" height="{height}" fill="url(#glow_{slug}_{mode})"/>

    <!-- Top-Right Private Commit Pill -->
    <rect x="{badge_x:.1f}" y="16" width="{badge_w:.1f}" height="19" rx="9.5" fill="{accent}" fill-opacity="{t["badge_bg_op"]}" stroke="{accent}" stroke-opacity="{t["badge_stroke_op"]}" stroke-width="1"/>
{badge_lock_svg}
    <text x="{badge_text_cx:.1f}" y="28.5" text-anchor="middle" class="mono" font-size="8.6" font-weight="600" letter-spacing="0.4" fill="{accent}">{xml_text(badge_text)}</text>

    <!-- Title -->
    <text x="20" y="{title_y}" class="sans" font-size="{title_size}" font-weight="700" letter-spacing="-0.3" fill="{t["text"]}">{xml_text(title)}</text>

    <!-- Bespoke Visual Motif -->
{motif_art}

    <!-- Description -->
    <text x="20" y="82" class="sans" font-size="11.5" fill="{t["subtext"]}">{xml_text(desc_lines[0])}</text>
    <text x="20" y="99" class="sans" font-size="11.5" fill="{t["subtext"]}">{xml_text(desc_lines[1])}</text>
    <text x="20" y="116" class="sans" font-size="11.5" fill="{t["subtext"]}">{xml_text(desc_lines[2])}</text>

    <!-- Tech Pills -->
{pill_svg}

    <!-- Bottom-Right Private Lock Indicator -->
{corner_lock_svg}
  </g>

  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="13" stroke="{t["border"]}" stroke-width="1"/>
</svg>
"""


def render_oss_contrib_card(
    *,
    slug: str,
    repo: str,
    title: str,
    lang: str,
    badge_accent: str,
    desc_lines: tuple[str, str, str],
    pills: list[str],
    stars: int,
    mode: str,
    width: int = 448,
    height: int = 172,
    **_extra: object,
) -> str:
    """Render a Tokyo Night contributed OSS repo Bento card with live star count."""
    t = PALETTES[mode]
    accent = t[badge_accent]
    extra_css, motif_art = _oss_motif(slug, t, width, accent)

    pill_y = height - 36
    max_right = float(width - 40)
    pill_svg = render_pills(pills, t, start_x=20.0, y=float(pill_y), gap=6.0, max_right=max_right)

    star_label = f"{stars:,} · {lang}" if stars > 0 else lang
    badge_w = round(max(82.0, len(star_label) * 5.8 + 28.0), 1)
    badge_x = round((width - 20.0) - badge_w, 1)
    badge_text_cx = round(badge_x + 19.0 + (badge_w - 21.0) / 2.0, 1)

    star_svg = render_star_glyph(badge_x + 7.5, 20.5, accent)
    arrow_svg = render_arrow_glyph(float(width - 32), float(pill_y + 5.5), accent, t["arrow_op"])

    owner = repo.split("/", 1)[0] if "/" in repo else repo
    aria = f"{repo} — {stars:,} stars · {lang}"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none" role="img" aria-label="{xml_text(aria)}">
  <defs>
    <linearGradient id="bg_{slug}_{mode}" x1="0" y1="0" x2="{width}" y2="{height}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["bg0"]}"/>
      <stop offset="100%" stop-color="{t["bg2"]}"/>
    </linearGradient>
    <radialGradient id="glow_{slug}_{mode}" cx="86%" cy="20%" r="58%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{t["bg0"]}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="clip_{slug}_{mode}">
      <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="13"/>
    </clipPath>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
{extra_css}
    </style>
  </defs>

  <g clip-path="url(#clip_{slug}_{mode})">
    <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="13" fill="url(#bg_{slug}_{mode})"/>
    <rect x="0" y="0" width="{width}" height="{height}" fill="url(#glow_{slug}_{mode})"/>

    <!-- Top-Right Live Stars & Language Pill -->
    <rect x="{badge_x:.1f}" y="16" width="{badge_w:.1f}" height="19" rx="9.5" fill="{accent}" fill-opacity="{t["badge_bg_op"]}" stroke="{accent}" stroke-opacity="{t["badge_stroke_op"]}" stroke-width="1"/>
{star_svg}
    <text x="{badge_text_cx:.1f}" y="28.5" text-anchor="middle" class="mono" font-size="8.6" font-weight="600" letter-spacing="0.4" fill="{accent}">{xml_text(star_label)}</text>

    <!-- Title + Org Namespace -->
    <text x="20" y="29" class="mono" font-size="10" fill="{t["muted"]}">{xml_text(owner)}/</text>
    <text x="20" y="54" class="sans" font-size="21" font-weight="700" letter-spacing="-0.3" fill="{t["text"]}">{xml_text(title)}</text>

    <!-- Visual Motif -->
{motif_art}

    <!-- Description -->
    <text x="20" y="79" class="sans" font-size="11.4" fill="{t["subtext"]}">{xml_text(desc_lines[0])}</text>
    <text x="20" y="95" class="sans" font-size="11.4" fill="{t["subtext"]}">{xml_text(desc_lines[1])}</text>
    <text x="20" y="111" class="sans" font-size="11.4" fill="{t["subtext"]}">{xml_text(desc_lines[2])}</text>

    <!-- Tech Pills -->
{pill_svg}

    <!-- Corner Link Arrow -->
{arrow_svg}
  </g>

  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="13" stroke="{t["border"]}" stroke-width="1"/>
</svg>
"""


def render_activity_overview_svg(stats: dict, mode: str) -> str:
    """Render combined Public + Private engineering activity overview SVG (820x148)."""
    t = PALETTES[mode]
    updated_date = str(stats.get("updated_date") or datetime.now(timezone.utc).strftime("%Y-%m-%d"))

    tiles = [
        {
            "label": "TOTAL COMMITS",
            "value": f"{int(stats['total_commits']):,}",
            "sub": f"{int(stats['private_commits']):,} private · {int(stats['public_commits']):,} public",
            "accent": t["primary"],
        },
        {
            "label": "LAST 12 MONTHS",
            "value": f"{int(stats['yearly_total']):,}",
            "sub": f"{int(stats['yearly_private']):,} private · {int(stats['yearly_public']):,} public",
            "accent": t["secondary"],
        },
        {
            "label": "ACTIVE REPOS",
            "value": f"{int(stats['total_repos']):,}",
            "sub": f"{int(stats['total_private_repos']):,} private · {int(stats['total_public_repos']):,} public",
            "accent": t["tertiary"],
        },
        {
            "label": "PRIVATE SHARE",
            "value": f"{int(stats['private_share_pct'])}%",
            "sub": "of default-branch commits",
            "accent": t["green"],
        },
    ]

    tile_svgs: list[str] = []
    for idx, tile in enumerate(tiles):
        x = 20 + idx * 198
        delay = 0.08 + idx * 0.07
        tile_svgs.append(
            f'  <g class="tile" style="animation-delay:{delay:.2f}s">\n'
            f'    <rect x="{x}" y="50" width="186" height="82" rx="9" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>\n'
            f'    <rect x="{x + 14}" y="63" width="12" height="3" rx="1.5" fill="{tile["accent"]}"/>\n'
            f'    <text x="{x + 31}" y="68" class="mono" font-size="9" font-weight="600" letter-spacing="0.8" fill="{t["muted"]}">{xml_text(tile["label"])}</text>\n'
            f'    <text x="{x + 14}" y="99" class="sans" font-size="24" font-weight="700" letter-spacing="-0.4" fill="{t["text"]}">{xml_text(tile["value"])}</text>\n'
            f'    <text x="{x + 14}" y="119" class="sans" font-size="10.8" fill="{t["subtext"]}">{xml_text(tile["sub"])}</text>\n'
            f"  </g>"
        )

    aria = (
        f"Engineering Overview: {stats['total_commits']} total commits, "
        f"{stats['yearly_total']} contributions in last 12 months, "
        f"{stats['total_repos']} active repositories"
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="820" height="148" viewBox="0 0 820 148" fill="none" role="img" aria-label="{xml_text(aria)}">
  <defs>
    <linearGradient id="bgOverview_{mode}" x1="0" y1="0" x2="820" y2="148" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["bg0"]}"/>
      <stop offset="100%" stop-color="{t["bg2"]}"/>
    </linearGradient>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      .tile {{ animation: tileIn 0.5s ease-out both; }}
      @keyframes tileIn {{
        from {{ opacity: 0; transform: translateY(4px); }}
        to {{ opacity: 1; transform: translateY(0); }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .tile {{ animation: none; }}
      }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="819" height="147" rx="12" fill="url(#bgOverview_{mode})" stroke="{t["border"]}" stroke-width="1"/>

  <text x="20" y="30" class="sans" font-size="15.5" font-weight="700" fill="{t["text"]}">Engineering Overview</text>
  <text x="196" y="30" class="sans" font-size="11.5" fill="{t["muted"]}">Public + private repositories · deduplicated commit history</text>

  <text x="680" y="29.5" text-anchor="end" class="mono" font-size="8.5" fill="{t["muted"]}">SYNCED {xml_text(updated_date)}</text>
  <rect x="690" y="16" width="110" height="19" rx="9.5" fill="{t["pill_bg"]}" stroke="{t["pill_stroke"]}" stroke-width="1"/>
  <text x="745" y="28.5" text-anchor="middle" class="mono" font-size="8.6" font-weight="600" letter-spacing="0.5" fill="{t["secondary"]}">PUBLIC + PRIVATE</text>

{chr(10).join(tile_svgs)}
</svg>
"""


def render_private_cyber_scene_svg(cards_with_commits: list[dict], mode: str) -> str:
    """Render 820x228 animated Cyberpunk skyline backdrop hosting floating private cards."""
    t = PALETTES[mode]
    cyber_css, cyber_art = render_cyberpunk_backdrop(
        820, 228, x_offset=0, t=t, mode=mode, uid="scene"
    )
    panel_fill_op = "0.86" if mode == "dark" else "0.92"

    panels: list[str] = []
    for idx, card in enumerate(cards_with_commits[:2]):
        px = 20 + idx * 398
        py = 22
        pw = 382
        ph = 184
        accent = t[card["badge_accent"]]
        commits = int(card.get("commits") or 0)
        title = str(card["title"])
        desc = card["desc_lines"]

        if commits == 1:
            badge_text = "PRIVATE · 1 COMMIT"
        elif commits > 1:
            badge_text = f"PRIVATE · {commits:,} COMMITS"
        else:
            badge_text = "PRIVATE"

        min_w = 84.0 if commits == 0 else 124.0
        badge_w = round(max(min_w, len(badge_text) * 5.8 + 28.0), 1)
        badge_x = round((px + pw - 16.0) - badge_w, 1)
        badge_text_cx = round(badge_x + 19.0 + (badge_w - 21.0) / 2.0, 1)

        title_size = "20" if len(title) <= 19 else "16.5"
        pill_svg = render_pills(
            card["pills"],
            t,
            start_x=float(px + 18),
            y=float(py + 146),
            gap=6.0,
            max_right=float(px + pw - 38),
        )
        badge_lock = render_lock_glyph(badge_x + 7.5, float(py + 19.2), accent, scale=0.82)
        corner_lock = render_lock_glyph(
            float(px + pw - 30), float(py + 150), t["muted"], scale=1.05, opacity=0.78, show_keyhole=True
        )

        panels.append(
            f'    <g>\n'
            f'      <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="12" fill="{t["bg0"]}" fill-opacity="{panel_fill_op}" stroke="{accent}" stroke-opacity="0.45" stroke-width="1"/>\n'
            f'      <rect x="{badge_x:.1f}" y="{py + 15}" width="{badge_w:.1f}" height="19" rx="9.5" fill="{accent}" fill-opacity="{t["badge_bg_op"]}" stroke="{accent}" stroke-opacity="{t["badge_stroke_op"]}" stroke-width="1"/>\n'
            f"{badge_lock}\n"
            f'      <text x="{badge_text_cx:.1f}" y="{py + 27.5:.1f}" text-anchor="middle" class="mono" font-size="8.6" font-weight="600" letter-spacing="0.4" fill="{accent}">{xml_text(badge_text)}</text>\n'
            f'      <text x="{px + 18}" y="{py + 54}" class="sans" font-size="{title_size}" font-weight="700" letter-spacing="-0.3" fill="{t["text"]}">{xml_text(title)}</text>\n'
            f'      <text x="{px + 18}" y="{py + 82}" class="sans" font-size="11.3" fill="{t["subtext"]}">{xml_text(desc[0])}</text>\n'
            f'      <text x="{px + 18}" y="{py + 99}" class="sans" font-size="11.3" fill="{t["subtext"]}">{xml_text(desc[1])}</text>\n'
            f'      <text x="{px + 18}" y="{py + 116}" class="sans" font-size="11.3" fill="{t["subtext"]}">{xml_text(desc[2])}</text>\n'
            f"{pill_svg}\n"
            f"{corner_lock}\n"
            f"    </g>"
        )

    names = ", ".join(str(c["title"]) for c in cards_with_commits[:2])
    aria = f"More Private Production Systems ({names}) inside animated Tokyo Night cyberpunk scene"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="820" height="228" viewBox="0 0 820 228" fill="none" role="img" aria-label="{xml_text(aria)}">
  <defs>
    <clipPath id="clipCyberScene_{mode}">
      <rect x="0.5" y="0.5" width="819" height="227" rx="14"/>
    </clipPath>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
{cyber_css}
    </style>
  </defs>

  <g clip-path="url(#clipCyberScene_{mode})">
{cyber_art}
{chr(10).join(panels)}
  </g>

  <rect x="0.5" y="0.5" width="819" height="227" rx="14" stroke="{t["border"]}" stroke-width="1"/>
</svg>
"""


def main() -> None:
    """Generate private Bento cards, cyberpunk drawer scene, OSS Bento cards, overview SVGs, and Top Languages."""
    assets_dir = REPO_ROOT / "assets"
    cards_dir = assets_dir / "cards"
    cards_dir.mkdir(parents=True, exist_ok=True)

    token = get_token()
    stats = fetch_private_and_combined_stats(token)
    oss_stars = fetch_oss_star_counts(token)
    repo_counts = stats["repo_commit_counts"]

    drawer_payload = [
        {**card, "commits": int(repo_counts.get(card["repo"].lower(), 0))}
        for card in PRIVATE_DRAWER_CARDS
    ]

    for mode in ("dark", "light"):
        (assets_dir / f"activity-overview-{mode}.svg").write_text(
            render_activity_overview_svg(stats, mode), encoding="utf-8"
        )
        (assets_dir / f"drawer-private-scene-{mode}.svg").write_text(
            render_private_cyber_scene_svg(drawer_payload, mode), encoding="utf-8"
        )
        for card in PRIVATE_CARDS:
            commits = int(repo_counts.get(card["repo"].lower(), 0))
            svg = render_private_card(**card, commits=commits, mode=mode)
            (cards_dir / f"{card['slug']}-{mode}.svg").write_text(svg, encoding="utf-8")
        for oss_card in OSS_CONTRIB_CARDS:
            stars = int(oss_stars.get(oss_card["repo"].lower(), 0))
            svg = render_oss_contrib_card(**oss_card, stars=stars, mode=mode)
            (cards_dir / f"{oss_card['slug']}-{mode}.svg").write_text(svg, encoding="utf-8")

    shares, repo_count = generate_top_langs_svgs(token, include_private=True, assets_dir=assets_dir)
    lang_summary = ", ".join(f"{lang} {pct:.1f}%" for lang, pct in shares)
    stars_summary = ", ".join(f"{c['title']}={oss_stars.get(c['repo'].lower(), 0)}" for c in OSS_CONTRIB_CARDS)
    print(
        f"Generated 2 private Spotlight cards, cyberpunk private drawer scene SVGs, 6 OSS Bento cards ({stars_summary}), "
        f"activity-overview SVGs ({stats['total_commits']} commits: {stats['private_commits']} private / "
        f"{stats['public_commits']} public; {stats['yearly_total']} yearly; {stats['total_repos']} repos), "
        f"and top-langs ({repo_count} owned non-fork repos: {lang_summary})."
    )


if __name__ == "__main__":
    main()
