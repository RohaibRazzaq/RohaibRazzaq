#!/usr/bin/env python3
"""
Generate dual-theme private project showcase cards, combined public+private
engineering overview SVGs, and refresh all-repo Top Languages SVGs.
"""

from __future__ import annotations

import os
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.generate_top_langs import generate_top_langs_svgs, get_token, post_graphql
from scripts.palette import PALETTES, render_pills, xml_text

USERNAME = "RohaibRazzaq"

PRIVATE_CARDS = [
    {
        "slug": "priv-getting-backlinks",
        "repo": "RohaibRazzaq/getting-backlinks",
        "title": "getting-backlinks",
        "eyebrow": "OUTREACH · ENGINE",
        "badge_accent": "primary",
        "desc_lines": (
            "Multi-property outreach & lead-mining engine",
            "with CSV/Drive campaigns, ContactOut, Upwork",
            "& GitHub lead mining, AI copy & reply inbox.",
        ),
        "pills": ["Python", "TypeScript", "PL/pgSQL", "Outreach"],
    },
    {
        "slug": "priv-bgt-prismcart",
        "repo": "RohaibRazzaq/BGT-PrismCart",
        "title": "BGT-PrismCart",
        "eyebrow": "MOBILE · E-COMMERCE",
        "badge_accent": "secondary",
        "desc_lines": (
            "Flutter & Firebase retail store platform with",
            "customer storefront, super-admin console, and",
            "E-Robo AI assistant with Urdu voice shopping.",
        ),
        "pills": ["Flutter", "Dart", "Firebase", "AI Chat"],
    },
    {
        "slug": "priv-saferweb-automation",
        "repo": "RohaibRazzaq/SaferWeb-Automation",
        "title": "SaferWeb-Automation",
        "eyebrow": "DESKTOP · AUTOMATION",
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
        "eyebrow": "AI · API GATEWAY",
        "badge_accent": "primary",
        "desc_lines": (
            "Unified async API gateway bridging web AI",
            "models (ChatGPT, Claude, Gemini, Grok, Kimi)",
            "with dynamic model selection & file uploads.",
        ),
        "pills": ["Python", "Async API", "Browser", "LLMs"],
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


def _private_motif(slug: str, t: dict[str, str]) -> tuple[str, str]:
    """Return card-specific animation CSS and top-right vector motif (x=332..388, y=43..76)."""
    p = t["primary"]
    s = t["secondary"]
    i = t["tertiary"]
    fill = t["node_fill"]

    if slug == "priv-getting-backlinks":
        css = """
      .priv-flow { stroke-dasharray: 12 36; animation: privDash 3.2s linear infinite; }
      .priv-pulse { animation: privBeat 2.8s ease-in-out infinite; }
      @keyframes privDash {
        from { stroke-dashoffset: 48; }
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
    <path d="M 336 48 L 360 59 L 384 48" stroke="{p}" stroke-opacity="0.32" stroke-width="1.5" fill="none"/>
    <path d="M 360 59 L 360 72" stroke="{s}" stroke-opacity="0.35" stroke-width="1.6"/>
    <path class="priv-flow" d="M 336 48 L 360 59 L 360 72" stroke="{p}" stroke-width="1.8" fill="none" stroke-linecap="round"/>
    <circle cx="336" cy="48" r="4" fill="{fill}" stroke="{p}" stroke-width="1.6"/>
    <circle cx="384" cy="48" r="4" fill="{fill}" stroke="{i}" stroke-width="1.6"/>
    <circle class="priv-pulse" cx="360" cy="59" r="5" fill="{fill}" stroke="{s}" stroke-width="1.8"/>
    <circle cx="360" cy="72" r="3.5" fill="{fill}" stroke="{s}" stroke-width="1.6"/>"""
        return css, art

    if slug == "priv-bgt-prismcart":
        css = """
      .priv-float { animation: privFloat 3.8s ease-in-out infinite; }
      @keyframes privFloat {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-3px); }
      }
      @media (prefers-reduced-motion: reduce) {
        .priv-float { animation: none; }
      }"""
        art = f"""
    <rect x="334" y="44" width="52" height="32" rx="7" fill="{fill}" stroke="{t["border"]}" stroke-width="1.3"/>
    <g class="priv-float">
      <polygon points="351,51 360,56 351,61 342,56" fill="{s}" fill-opacity="0.22" stroke="{s}" stroke-width="1.4"/>
      <line x1="365" y1="54" x2="379" y2="54" stroke="{p}" stroke-width="2" stroke-linecap="round"/>
      <line x1="365" y1="61" x2="375" y2="61" stroke="{t["muted"]}" stroke-width="1.8" stroke-linecap="round"/>
    </g>"""
        return css, art

    if slug == "priv-saferweb-automation":
        css = """
      .priv-scan { animation: privScan 3.6s ease-in-out infinite; }
      @keyframes privScan {
        0%, 100% { transform: translateY(0); opacity: 0.9; }
        50% { transform: translateY(18px); opacity: 0.4; }
      }
      @media (prefers-reduced-motion: reduce) {
        .priv-scan { animation: none; }
      }"""
        art = f"""
    <rect x="334" y="44" width="52" height="32" rx="6" fill="{fill}" stroke="{t["border"]}" stroke-width="1.3"/>
    <line x1="341" y1="53" x2="379" y2="53" stroke="{i}" stroke-opacity="0.5" stroke-width="1.6" stroke-linecap="round"/>
    <line x1="341" y1="60" x2="372" y2="60" stroke="{t["track"]}" stroke-width="1.8" stroke-linecap="round"/>
    <line x1="341" y1="67" x2="365" y2="67" stroke="{t["track"]}" stroke-width="1.8" stroke-linecap="round"/>
    <line class="priv-scan" x1="337" y1="49" x2="383" y2="49" stroke="{i}" stroke-width="1.8" stroke-linecap="round"/>"""
        return css, art

    css = """
      .priv-hub { animation: privHub 3.2s ease-in-out infinite; transform-origin: 360px 60px; }
      @keyframes privHub {
        0%, 100% { opacity: 0.85; transform: scale(1); }
        50% { opacity: 0.3; transform: scale(1.28); }
      }
      @media (prefers-reduced-motion: reduce) {
        .priv-hub { animation: none; }
      }"""
    art = f"""
    <line x1="340" y1="48" x2="360" y2="60" stroke="{p}" stroke-opacity="0.38" stroke-width="1.4"/>
    <line x1="380" y1="48" x2="360" y2="60" stroke="{s}" stroke-opacity="0.38" stroke-width="1.4"/>
    <line x1="340" y1="72" x2="360" y2="60" stroke="{i}" stroke-opacity="0.38" stroke-width="1.4"/>
    <line x1="380" y1="72" x2="360" y2="60" stroke="{p}" stroke-opacity="0.38" stroke-width="1.4"/>
    <circle class="priv-hub" cx="360" cy="60" r="10" stroke="{p}" stroke-width="1.1" fill="none"/>
    <circle cx="360" cy="60" r="5" fill="{fill}" stroke="{p}" stroke-width="1.8"/>
    <circle cx="340" cy="48" r="3.4" fill="{fill}" stroke="{p}" stroke-width="1.5"/>
    <circle cx="380" cy="48" r="3.4" fill="{fill}" stroke="{s}" stroke-width="1.5"/>
    <circle cx="340" cy="72" r="3.4" fill="{fill}" stroke="{i}" stroke-width="1.5"/>
    <circle cx="380" cy="72" r="3.4" fill="{fill}" stroke="{p}" stroke-width="1.5"/>"""
    return css, art


def render_private_card(
    *,
    slug: str,
    title: str,
    eyebrow: str,
    badge_accent: str,
    desc_lines: tuple[str, str, str],
    pills: list[str],
    commits: int,
    mode: str,
    **_extra: object,
) -> str:
    """Render a dual-theme private project showcase card SVG matching Featured Work sizing."""
    t = PALETTES[mode]
    accent = t[badge_accent]
    extra_css, motif_art = _private_motif(slug, t)
    pill_svg = render_pills(pills, t, start_x=20.0, y=148.0, gap=6.0, max_right=372.0)

    if commits == 1:
        badge_text = "PRIVATE · 1 COMMIT"
    elif commits > 1:
        badge_text = f"PRIVATE · {commits:,} COMMITS"
    else:
        badge_text = "PRIVATE"

    badge_w = round(max(86.0 if commits == 0 else 124.0, len(badge_text) * 5.8 + 30.0), 1)
    badge_x = round(392.0 - badge_w, 1)
    badge_text_cx = round(badge_x + 20.0 + (badge_w - 22.0) / 2.0, 1)

    if len(title) <= 18:
        title_size = "22"
    elif len(title) <= 23:
        title_size = "19.5"
    else:
        title_size = "17.5"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="412" height="184" viewBox="0 0 412 184" fill="none" role="img" aria-label="{xml_text(title)} — {xml_text(badge_text)}">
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

    <!-- Private Commit Pill Badge -->
    <rect x="{badge_x:.1f}" y="17" width="{badge_w:.1f}" height="19" rx="9.5" fill="{accent}" fill-opacity="{t["badge_bg_op"]}" stroke="{accent}" stroke-opacity="{t["badge_stroke_op"]}" stroke-width="1"/>
    <g transform="translate({badge_x + 8.5:.1f}, 21.5)">
      <path d="M2.5 4.2V3.1a2 2 0 1 1 4 0v1.1" stroke="{accent}" stroke-width="1.15" stroke-linecap="round"/>
      <rect x="1.3" y="4.2" width="6.4" height="4.8" rx="1.2" stroke="{accent}" stroke-width="1.15"/>
    </g>
    <text x="{badge_text_cx:.1f}" y="29.5" text-anchor="middle" class="mono" font-size="8.6" font-weight="600" letter-spacing="0.4" fill="{accent}">{xml_text(badge_text)}</text>

    <!-- Title -->
    <text x="20" y="61" class="sans" font-size="{title_size}" font-weight="700" letter-spacing="-0.3" fill="{t["text"]}">{xml_text(title)}</text>

    <!-- Bespoke Visual Motif -->
{motif_art}

    <!-- Description -->
    <text x="20" y="95" class="sans" font-size="11.6" fill="{t["subtext"]}">{xml_text(desc_lines[0])}</text>
    <text x="20" y="112" class="sans" font-size="11.6" fill="{t["subtext"]}">{xml_text(desc_lines[1])}</text>
    <text x="20" y="129" class="sans" font-size="11.6" fill="{t["subtext"]}">{xml_text(desc_lines[2])}</text>

    <!-- Tech Pills -->
{pill_svg}

    <!-- Bottom-Right Private Lock Indicator -->
    <g transform="translate(378, 151)" opacity="0.72">
      <path d="M3.5 5.6V4a2.7 2.7 0 0 1 5.4 0v1.6" stroke="{t["muted"]}" stroke-width="1.35" stroke-linecap="round"/>
      <rect x="1.8" y="5.6" width="8.8" height="6.8" rx="1.7" stroke="{t["muted"]}" stroke-width="1.35"/>
      <circle cx="6.2" cy="9" r="0.9" fill="{t["muted"]}"/>
    </g>
  </g>

  <rect x="0.5" y="0.5" width="411" height="183" rx="13" stroke="{t["border"]}" stroke-width="1"/>
</svg>
"""


def render_activity_overview_svg(stats: dict, mode: str) -> str:
    """Render combined Public + Private engineering activity overview SVG (810x148)."""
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
            "accent": t["secondary"],
        },
    ]

    tile_svgs: list[str] = []
    for idx, tile in enumerate(tiles):
        x = 20 + idx * 196
        delay = 0.08 + idx * 0.08
        tile_svgs.append(
            f'  <g class="tile" style="animation-delay:{delay:.2f}s">\n'
            f'    <rect x="{x}" y="50" width="182" height="82" rx="9" fill="{t["pill_bg"]}" stroke="{t["border"]}" stroke-width="1"/>\n'
            f'    <circle cx="{x + 15}" cy="66" r="2.7" fill="{tile["accent"]}"/>\n'
            f'    <text x="{x + 23}" y="69" class="mono" font-size="9" font-weight="600" letter-spacing="0.8" fill="{t["muted"]}">{xml_text(tile["label"])}</text>\n'
            f'    <text x="{x + 14}" y="99" class="sans" font-size="24" font-weight="700" letter-spacing="-0.4" fill="{t["text"]}">{xml_text(tile["value"])}</text>\n'
            f'    <text x="{x + 14}" y="119" class="sans" font-size="10.8" fill="{t["subtext"]}">{xml_text(tile["sub"])}</text>\n'
            f"  </g>"
        )

    aria = (
        f"Engineering Overview: {stats['total_commits']} total commits, "
        f"{stats['yearly_total']} contributions in last 12 months, "
        f"{stats['total_repos']} active repositories"
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="810" height="148" viewBox="0 0 810 148" fill="none" role="img" aria-label="{xml_text(aria)}">
  <defs>
    <linearGradient id="bgOverview_{mode}" x1="0" y1="0" x2="810" y2="148" gradientUnits="userSpaceOnUse">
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

  <rect x="0.5" y="0.5" width="809" height="147" rx="12" fill="url(#bgOverview_{mode})" stroke="{t["border"]}" stroke-width="1"/>

  <text x="20" y="30" class="sans" font-size="15.5" font-weight="700" fill="{t["primary"]}">Engineering Overview</text>
  <text x="196" y="30" class="sans" font-size="11.5" fill="{t["muted"]}">Public + private repositories · deduplicated commit history</text>

  <text x="670" y="29.5" text-anchor="end" class="mono" font-size="8.5" fill="{t["muted"]}">SYNCED {xml_text(updated_date)}</text>
  <rect x="680" y="16" width="110" height="19" rx="9.5" fill="{t["pill_bg"]}" stroke="{t["pill_stroke"]}" stroke-width="1"/>
  <text x="735" y="28.5" text-anchor="middle" class="mono" font-size="8.6" font-weight="600" letter-spacing="0.5" fill="{t["secondary"]}">PUBLIC + PRIVATE</text>

{chr(10).join(tile_svgs)}
</svg>
"""


def main() -> None:
    """Generate private project cards, combined overview SVGs, and all-repo Top Languages SVGs."""
    assets_dir = REPO_ROOT / "assets"
    cards_dir = assets_dir / "cards"
    cards_dir.mkdir(parents=True, exist_ok=True)

    token = get_token()
    stats = fetch_private_and_combined_stats(token)
    repo_counts = stats["repo_commit_counts"]

    for mode in ("dark", "light"):
        (assets_dir / f"activity-overview-{mode}.svg").write_text(
            render_activity_overview_svg(stats, mode), encoding="utf-8"
        )
        for card in PRIVATE_CARDS:
            commits = int(repo_counts.get(card["repo"].lower(), 0))
            svg = render_private_card(**card, commits=commits, mode=mode)
            (cards_dir / f"{card['slug']}-{mode}.svg").write_text(svg, encoding="utf-8")

    shares, repo_count = generate_top_langs_svgs(token, include_private=True, assets_dir=assets_dir)
    lang_summary = ", ".join(f"{lang} {pct:.1f}%" for lang, pct in shares)
    print(
        f"Generated 4 private cards, activity-overview dark & light SVGs "
        f"({stats['total_commits']} total commits: {stats['private_commits']} private / "
        f"{stats['public_commits']} public; {stats['yearly_total']} yearly; "
        f"{stats['total_repos']} active repos), and top-langs ({repo_count} owned non-fork repos: {lang_summary})."
    )


if __name__ == "__main__":
    main()
