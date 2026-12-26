"""Adversarial verification suite for RohaibRazzaq Tokyo Night Bento SVGs, scripts, and README."""

from __future__ import annotations

import io
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts import generate_oss_card, generate_private_showcase, generate_top_langs, palette

EXPECTED_SVGS = [
    "assets/hero-dark.svg",
    "assets/hero-light.svg",
    "assets/stack-bento-dark.svg",
    "assets/stack-bento-light.svg",
    "assets/footer-dark.svg",
    "assets/footer-light.svg",
    "assets/drawer-oss-moon-dark.svg",
    "assets/drawer-oss-moon-light.svg",
    "assets/drawer-private-cyber-dark.svg",
    "assets/drawer-private-cyber-light.svg",
    "assets/drawer-private-scene-dark.svg",
    "assets/drawer-private-scene-light.svg",
    "assets/drawer-snake-neon-dark.svg",
    "assets/drawer-snake-neon-light.svg",
    "assets/top-langs-dark.svg",
    "assets/top-langs-light.svg",
    "assets/activity-overview-dark.svg",
    "assets/activity-overview-light.svg",
    "assets/cards/rahpdf-dark.svg",
    "assets/cards/rahpdf-light.svg",
    "assets/cards/beacon-dark.svg",
    "assets/cards/beacon-light.svg",
    "assets/cards/screen-mirror-dark.svg",
    "assets/cards/screen-mirror-light.svg",
    "assets/cards/automatedbot-dark.svg",
    "assets/cards/automatedbot-light.svg",
    "assets/cards/recipe-finder-dark.svg",
    "assets/cards/recipe-finder-light.svg",
    "assets/cards/oss-dark.svg",
    "assets/cards/oss-light.svg",
    "assets/cards/priv-getting-backlinks-dark.svg",
    "assets/cards/priv-getting-backlinks-light.svg",
    "assets/cards/priv-bgt-prismcart-dark.svg",
    "assets/cards/priv-bgt-prismcart-light.svg",
    "assets/cards/oss-agent-security-dark.svg",
    "assets/cards/oss-agent-security-light.svg",
    "assets/cards/oss-hookdeck-cli-dark.svg",
    "assets/cards/oss-hookdeck-cli-light.svg",
    "assets/cards/oss-corvus-dark.svg",
    "assets/cards/oss-corvus-light.svg",
    "assets/cards/oss-glide-dark.svg",
    "assets/cards/oss-glide-light.svg",
    "assets/cards/oss-backlot-dark.svg",
    "assets/cards/oss-backlot-light.svg",
    "assets/cards/oss-go-magnetar-dark.svg",
    "assets/cards/oss-go-magnetar-light.svg",
]


def _fake_urlopen(payload: dict):
    raw = json.dumps(payload).encode("utf-8")

    class _Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            self.close()

    return lambda *_args, **_kwargs: _Resp(raw)


def test_all_46_svgs_exist_parse_respect_reduced_motion_and_craft_floor() -> None:
    actual = sorted(p.relative_to(REPO_ROOT).as_posix() for p in (REPO_ROOT / "assets").rglob("*.svg"))
    assert actual == sorted(EXPECTED_SVGS)

    for rel in EXPECTED_SVGS:
        text = (REPO_ROOT / rel).read_text(encoding="utf-8")
        root = ET.fromstring(text)
        assert root.attrib.get("role") == "img", f"Missing role='img' in {rel}"
        assert root.attrib.get("aria-label", "").strip(), f"Missing aria-label in {rel}"
        assert "@media (prefers-reduced-motion: reduce)" in text, (
            f"Missing reduced-motion media query in {rel}"
        )
        # Craft-floor check: no gradient text fills on <text> nodes.
        for elem in root.iter():
            if elem.tag.endswith("text"):
                fill = elem.attrib.get("fill", "")
                assert not fill.startswith("url("), f"Gradient text disallowed in {rel}: {fill}"


def test_all_card_and_stack_pills_stay_within_bounds() -> None:
    for card_path in sorted((REPO_ROOT / "assets" / "cards").glob("*.svg")):
        root = ET.fromstring(card_path.read_text(encoding="utf-8"))
        card_width = float(root.attrib["width"])
        card_height = float(root.attrib["height"])
        expected_pill_y = str(int(card_height) - 36)
        pill_rects = [
            e
            for e in root.iter()
            if e.tag.endswith("rect") and e.attrib.get("y") == expected_pill_y
        ]
        assert pill_rects, f"Expected pill row at y={expected_pill_y} in {card_path.name}"
        for elem in pill_rects:
            right_edge = float(elem.attrib["x"]) + float(elem.attrib["width"])
            assert right_edge < card_width - 30.0, (
                f"Pill overflow in {card_path.name}: right={right_edge:.1f} >= {card_width - 30.0}"
            )

    for stack_path in sorted((REPO_ROOT / "assets").glob("stack-bento-*.svg")):
        root = ET.fromstring(stack_path.read_text(encoding="utf-8"))
        for elem in root.iter():
            if elem.tag.endswith("rect") and elem.attrib.get("height") == "21":
                x = float(elem.attrib["x"])
                right = x + float(elem.attrib["width"])
                cell_limit = 392.0 if x < 410.0 else 788.0
                assert right <= cell_limit, (
                    f"Stack Bento pill overflow in {stack_path.name}: right={right:.1f} > {cell_limit}"
                )

    for scene_path in sorted((REPO_ROOT / "assets").glob("drawer-private-scene-*.svg")):
        root = ET.fromstring(scene_path.read_text(encoding="utf-8"))
        panel_pills = [
            e
            for e in root.iter()
            if e.tag.endswith("rect") and e.attrib.get("y") == "168" and e.attrib.get("height") == "21"
        ]
        assert panel_pills, f"Expected floating panel pills in {scene_path.name}"
        for elem in panel_pills:
            x = float(elem.attrib["x"])
            right = x + float(elem.attrib["width"])
            panel_limit = 364.0 if x < 410.0 else 762.0
            assert right <= panel_limit, (
                f"Cyber scene pill overflow in {scene_path.name}: right={right:.1f} > {panel_limit}"
            )


def test_palette_pill_overflow_raises_value_error() -> None:
    with pytest.raises(ValueError, match="exceeding max_right"):
        palette.render_pills(
            ["VeryLongTechnologyNameOne", "VeryLongTechnologyNameTwo", "AnotherExtraLongTag"],
            palette.PALETTES["dark"],
        )


def test_oss_card_handles_zero_open_merged_private_own_and_escaping(tmp_path: Path) -> None:
    for mode in ("dark", "light"):
        svg_empty = generate_oss_card.render_oss_svg([], [], mode)
        ET.fromstring(svg_empty)
        assert "ACTIVE CONTRIBUTOR" in svg_empty

    gql_payload = {
        "data": {
            "search": {
                "pageInfo": {"hasNextPage": False, "endCursor": None},
                "nodes": [
                    {
                        "state": "OPEN",
                        "url": "https://github.com/RohaibRazzaq/private-self/pull/1",
                        "title": "Self PR must be skipped",
                        "mergedAt": None,
                        "updatedAt": "2026-12-10T00:00:00Z",
                        "repository": {
                            "name": "private-self",
                            "nameWithOwner": "RohaibRazzaq/private-self",
                            "stargazerCount": 999,
                            "isPrivate": False,
                        },
                    },
                    {
                        "state": "MERGED",
                        "url": "https://github.com/secret/repo/pull/2",
                        "title": "Private repo PR must be skipped",
                        "mergedAt": "2026-12-10T00:00:00Z",
                        "updatedAt": "2026-12-10T00:00:00Z",
                        "repository": {
                            "name": "repo",
                            "nameWithOwner": "secret/repo",
                            "stargazerCount": 500,
                            "isPrivate": True,
                        },
                    },
                    {
                        "state": "MERGED",
                        "url": "https://github.com/acme/<script>&\"xss/pull/3",
                        "title": "Fix bug",
                        "mergedAt": "2026-12-10T00:00:00Z",
                        "updatedAt": "2026-12-10T00:00:00Z",
                        "repository": {
                            "name": '<script>&"xss',
                            "nameWithOwner": 'acme/<script>&"xss',
                            "stargazerCount": 120,
                            "isPrivate": False,
                        },
                    },
                    {
                        "state": "OPEN",
                        "url": "https://github.com/wmentor/go-magnetar/pull/669",
                        "title": "Fix path traversal",
                        "mergedAt": None,
                        "updatedAt": "2026-12-11T00:00:00Z",
                        "repository": {
                            "name": "go-magnetar",
                            "nameWithOwner": "wmentor/go-magnetar",
                            "stargazerCount": 31,
                            "isPrivate": False,
                        },
                    },
                ],
            }
        }
    }
    with patch("urllib.request.urlopen", side_effect=_fake_urlopen(gql_payload)):
        merged, opened = generate_oss_card.fetch_public_oss_prs("tok")

    assert len(merged) == 1
    assert len(opened) == 1
    assert all("RohaibRazzaq/" not in x["full"] and "secret/" not in x["full"] for x in merged + opened)

    svg_merged = generate_oss_card.render_oss_svg(merged, opened, "dark")
    ET.fromstring(svg_merged)
    assert "1 MERGED · 1 OPEN" in svg_merged
    assert "&lt;script&gt;&amp;&quot;xss" in svg_merged

    svg_open_only = generate_oss_card.render_oss_svg([], opened, "light")
    ET.fromstring(svg_open_only)
    assert "1 OPEN" in svg_open_only

    readme_copy = tmp_path / "README.md"
    readme_copy.write_text((REPO_ROOT / "README.md").read_text(encoding="utf-8"), encoding="utf-8")
    assert generate_oss_card.update_readme_links(readme_copy, merged, opened) is True
    assert generate_oss_card.update_readme_links(readme_copy, merged, opened) is False


def test_top_langs_handles_zero_and_aggregates_top5_plus_other() -> None:
    empty_payload = {
        "data": {
            "user": {
                "repositories": {
                    "pageInfo": {"hasNextPage": False, "endCursor": None},
                    "nodes": [
                        {
                            "name": "RohaibRazzaq",
                            "isPrivate": False,
                            "languages": {"edges": [{"size": 99999, "node": {"name": "Python"}}]},
                        }
                    ],
                }
            }
        }
    }
    with patch("urllib.request.urlopen", side_effect=_fake_urlopen(empty_payload)):
        shares, count = generate_top_langs.fetch_language_totals("tok")
    assert count == 0
    assert shares == [("No data", 100.0)]
    ET.fromstring(generate_top_langs.render_top_langs_svg(shares, count, "dark"))

    multi_payload = {
        "data": {
            "user": {
                "repositories": {
                    "pageInfo": {"hasNextPage": False, "endCursor": None},
                    "nodes": [
                        {
                            "name": "app-one",
                            "isPrivate": False,
                            "languages": {
                                "edges": [
                                    {"size": 500, "node": {"name": "Go"}},
                                    {"size": 300, "node": {"name": "Python"}},
                                    {"size": 100, "node": {"name": "TypeScript"}},
                                    {"size": 40, "node": {"name": "HTML"}},
                                    {"size": 30, "node": {"name": "CSS"}},
                                    {"size": 20, "node": {"name": "Shell"}},
                                    {"size": 10, "node": {"name": "Dockerfile"}},
                                ]
                            },
                        }
                    ],
                }
            }
        }
    }
    with patch("urllib.request.urlopen", side_effect=_fake_urlopen(multi_payload)):
        shares_multi, count_multi = generate_top_langs.fetch_language_totals("tok")
    assert count_multi == 1
    assert [name for name, _ in shares_multi] == ["Go", "Python", "TypeScript", "HTML", "CSS", "Other"]
    assert abs(sum(pct for _, pct in shares_multi) - 100.0) < 0.05
    ET.fromstring(generate_top_langs.render_top_langs_svg(shares_multi, count_multi, "light"))


def test_readme_assets_dual_themes_spotlight_order_and_zero_reference_leftovers() -> None:
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")

    for rel in re.findall(r"\./assets/[A-Za-z0-9_./-]+\.svg", readme):
        assert (REPO_ROOT / rel.lstrip("./")).exists(), f"Missing README asset: {rel}"

    pictures = re.findall(r"<picture>[\s\S]*?</picture>", readme)
    assert len(pictures) >= 24
    for idx, pic in enumerate(pictures, start=1):
        assert "prefers-color-scheme: dark" in pic, f"<picture> #{idx} missing dark source"
        assert "prefers-color-scheme: light" in pic, f"<picture> #{idx} missing light source"

    # Verify Top 6 Spotlight Priority order sits strictly before expanded section headers.
    spotlight_head = readme.split("drawer-oss-moon", 1)[0]
    expected_spotlight = [
        "priv-getting-backlinks",
        "priv-bgt-prismcart",
        "oss-agent-security",
        "oss-hookdeck-cli",
        "oss-corvus",
        "oss-glide",
    ]
    positions = [spotlight_head.index(slug) for slug in expected_spotlight]
    assert positions == sorted(positions), "Top 6 spotlight cards are not in priority order"

    # Verify 3D Skyline dual-theme entries in Activity section.
    assert "profile-tokyo-night-dark.svg" in readme
    assert "profile-tokyo-night-light.svg" in readme

    # Guard against native <details>/<summary> disclosure arrows and trailing whitespace
    # before </picture></a> (avoids 2px blue underline tick).
    assert "<details>" not in readme
    assert "<summary>" not in readme
    assert not re.search(r"\s+</picture></a>", readme), (
        "Remove trailing whitespace inside <a> before </picture></a>"
    )

    forbidden = "SMAbbas" + "Hussain"
    self_path = Path(__file__).resolve()
    for path in REPO_ROOT.rglob("*"):
        if (
            path.is_file()
            and path.resolve() != self_path
            and ".git" not in path.parts
            and "__pycache__" not in path.parts
        ):
            content = path.read_text(encoding="utf-8", errors="ignore")
            assert forbidden not in content, f"Leftover reference handle in {path}"


def test_private_showcase_ownership_and_sha_deduplication() -> None:
    def router(req, **_kwargs):
        body = json.loads(req.data.decode("utf-8"))
        q = body["query"]
        if "contributionsCollection" in q:
            payload = {
                "data": {
                    "viewer": {
                        "id": "U_VIEWER",
                        "login": "RohaibRazzaq",
                        "contributionsCollection": {
                            "totalCommitContributions": 20,
                            "restrictedContributionsCount": 90,
                            "contributionCalendar": {"totalContributions": 120},
                        },
                    }
                }
            }
        elif "ownerAffiliations: [OWNER]" in q:
            payload = {
                "data": {
                    "viewer": {
                        "repositories": {
                            "pageInfo": {"hasNextPage": False, "endCursor": None},
                            "nodes": [
                                {
                                    "nameWithOwner": "RohaibRazzaq/getting-backlinks",
                                    "isPrivate": True,
                                    "owner": {"login": "RohaibRazzaq"},
                                    "defaultBranchRef": {
                                        "name": "main",
                                        "target": {
                                            "history": {
                                                "totalCount": 4,
                                                "pageInfo": {"hasNextPage": True, "endCursor": "c2"},
                                                "nodes": [{"oid": "c1"}, {"oid": "c2"}],
                                            }
                                        },
                                    },
                                },
                                {
                                    "nameWithOwner": "RohaibRazzaq/pub-app",
                                    "isPrivate": False,
                                    "owner": {"login": "RohaibRazzaq"},
                                    "defaultBranchRef": {
                                        "name": "main",
                                        "target": {
                                            "history": {
                                                "totalCount": 2,
                                                "pageInfo": {"hasNextPage": False, "endCursor": None},
                                                "nodes": [{"oid": "p1"}, {"oid": "p2"}],
                                            }
                                        },
                                    },
                                },
                                {
                                    "nameWithOwner": "RohaibRazzaq/empty-priv",
                                    "isPrivate": True,
                                    "owner": {"login": "RohaibRazzaq"},
                                    "defaultBranchRef": None,
                                },
                            ],
                        }
                    }
                }
            }
        elif "ownerAffiliations: [COLLABORATOR, ORGANIZATION_MEMBER]" in q:
            payload = {
                "data": {
                    "viewer": {
                        "repositories": {
                            "pageInfo": {"hasNextPage": False, "endCursor": None},
                            "nodes": [
                                {
                                    "nameWithOwner": "OrgA/mirror-backlinks",
                                    "isPrivate": True,
                                    "owner": {"login": "OrgA"},
                                    "defaultBranchRef": {
                                        "name": "main",
                                        "target": {
                                            "history": {
                                                "totalCount": 2,
                                                "pageInfo": {"hasNextPage": False, "endCursor": None},
                                                "nodes": [{"oid": "c1"}, {"oid": "u5"}],
                                            }
                                        },
                                    },
                                },
                                {
                                    "nameWithOwner": "OrgB/zero-mine",
                                    "isPrivate": True,
                                    "owner": {"login": "OrgB"},
                                    "defaultBranchRef": {
                                        "name": "main",
                                        "target": {
                                            "history": {
                                                "totalCount": 0,
                                                "pageInfo": {"hasNextPage": False, "endCursor": None},
                                                "nodes": [],
                                            }
                                        },
                                    },
                                },
                                {
                                    "nameWithOwner": "OrgC/pub-collab",
                                    "isPrivate": False,
                                    "owner": {"login": "OrgC"},
                                    "defaultBranchRef": {
                                        "name": "main",
                                        "target": {
                                            "history": {
                                                "totalCount": 1,
                                                "pageInfo": {"hasNextPage": False, "endCursor": None},
                                                "nodes": [{"oid": "pc1"}],
                                            }
                                        },
                                    },
                                },
                            ],
                        }
                    }
                }
            }
        else:
            payload = {
                "data": {
                    "repository": {
                        "defaultBranchRef": {
                            "target": {
                                "history": {
                                    "pageInfo": {"hasNextPage": False, "endCursor": None},
                                    "nodes": [{"oid": "c3"}, {"oid": "c4"}],
                                }
                            }
                        }
                    }
                }
            }
        return _fake_urlopen(payload)()

    with patch("urllib.request.urlopen", side_effect=router):
        stats = generate_private_showcase.fetch_private_and_combined_stats("tok")

    assert stats["repo_commit_counts"]["rohaibrazzaq/getting-backlinks"] == 4
    assert stats["repo_commit_counts"]["orga/mirror-backlinks"] == 2
    assert stats["private_commits"] == 5
    assert stats["public_commits"] == 3
    assert stats["total_commits"] == 8
    assert stats["private_share_pct"] == 62
    assert stats["yearly_total"] == 120
    assert stats["yearly_private"] == 90
    assert stats["yearly_public"] == 30
    assert stats["total_private_repos"] == 3
    assert stats["total_public_repos"] == 2
    assert stats["total_repos"] == 5


def test_oss_star_fetch_and_render_zero_large_and_escaping() -> None:
    mock_stars = {
        "data": {
            "r0": {"nameWithOwner": "solongate/agent-security", "stargazerCount": 1234},
            "r1": None,
        }
    }
    with patch("urllib.request.urlopen", side_effect=_fake_urlopen(mock_stars)):
        stars = generate_private_showcase.fetch_oss_star_counts(
            "tok", repos=["solongate/agent-security", "missing/repo"]
        )
    assert stars == {"solongate/agent-security": 1234}

    for mode in ("dark", "light"):
        svg_large = generate_private_showcase.render_oss_contrib_card(
            slug="oss-agent-security",
            repo="solongate/agent-security",
            title="agent-security",
            lang="GO",
            badge_accent="primary",
            desc_lines=("One", "Two", "Three"),
            pills=["Go", "Security"],
            stars=1234,
            mode=mode,
            width=448,
            height=172,
        )
        ET.fromstring(svg_large)
        assert "1,234 · GO" in svg_large

        svg_zero = generate_private_showcase.render_oss_contrib_card(
            slug="oss-glide",
            repo='acme/<xss>&"repo',
            title='<xss>&"Title',
            lang="TS",
            badge_accent="green",
            desc_lines=("Line <1>", "Line &2", 'Line "3"'),
            pills=["TS"],
            stars=0,
            mode=mode,
            width=356,
            height=172,
        )
        ET.fromstring(svg_zero)
        assert "&lt;xss&gt;&amp;&quot;Title" in svg_zero
        assert ">TS<" in svg_zero


def test_private_showcase_zero_commits_and_escaping() -> None:
    zero_stats = {
        "private_commits": 0,
        "public_commits": 0,
        "total_commits": 0,
        "private_share_pct": 0,
        "yearly_total": 0,
        "yearly_private": 0,
        "yearly_public": 0,
        "total_private_repos": 0,
        "total_public_repos": 0,
        "total_repos": 0,
        "updated_date": "2026-12-15",
    }
    for mode in ("dark", "light"):
        overview = generate_private_showcase.render_activity_overview_svg(zero_stats, mode)
        root = ET.fromstring(overview)
        assert root.attrib.get("role") == "img"
        assert "@media (prefers-reduced-motion: reduce)" in overview
        assert ">0%<" in overview

        card_zero = generate_private_showcase.render_private_card(
            slug="priv-getting-backlinks",
            title='App<&>"One',
            badge_accent="pink",
            desc_lines=("Line <1>", "Line &2", 'Line "3"'),
            pills=["Python"],
            commits=0,
            mode=mode,
        )
        ET.fromstring(card_zero)
        assert "&lt;&amp;&gt;&quot;One" in card_zero
        assert ">PRIVATE<" in card_zero

        card_one = generate_private_showcase.render_private_card(
            slug="priv-bgt-prismcart",
            title="SoloRepo",
            badge_accent="secondary",
            desc_lines=("One", "Two", "Three"),
            pills=["Dart"],
            commits=1,
            mode=mode,
            width=308,
            height=196,
            short_badge=True,
        )
        ET.fromstring(card_one)
        assert "1 COMMIT<" in card_one


def test_private_cards_layout_no_404_links_and_privacy_isolation() -> None:
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    for anchor in re.findall(r"<a\b[^>]*>(?:(?!</a>)[\s\S])*</a>", readme):
        assert "priv-" not in anchor and "drawer-private-scene" not in anchor, (
            f"Private showcase card must not be wrapped in clickable link: {anchor}"
        )

    for priv_svg in sorted((REPO_ROOT / "assets" / "cards").glob("priv-*.svg")):
        text = priv_svg.read_text(encoding="utf-8")
        assert "&#8599;" not in text, f"Private card {priv_svg.name} should not show external link arrow"
        root = ET.fromstring(text)
        pill_rects = [
            e
            for e in root.iter()
            if e.tag.endswith("rect") and e.attrib.get("y") == "16" and e.attrib.get("height") == "19"
        ]
        assert len(pill_rects) == 1
        assert float(pill_rects[0].attrib["x"]) > 170.0

    for scene_svg in sorted((REPO_ROOT / "assets").glob("drawer-private-scene-*.svg")):
        text = scene_svg.read_text(encoding="utf-8")
        assert "&#8599;" not in text, f"Private cyber scene {scene_svg.name} must not show link arrow"
        root = ET.fromstring(text)
        titles = [e for e in root.iter() if e.tag.endswith("text") and e.attrib.get("y") == "76"]
        assert len(titles) == 2
        long_title = next(e for e in titles if "relay-Ai-automation-browser" in (e.text or ""))
        assert float(long_title.attrib["font-size"]) <= 17.5


    non_featured_private = [
        "detroitsol",
        "pdf_editor_cc",
        "HandleIT",
        "CryptoSentry",
        "BitBashOwn",
        "petzbe",
        "Content_pipeline",
        "pochuyev123-afk",
        "zainsaleh230",
        "HaseebAther",
        "CryinMonk",
    ]
    public_surface = [readme] + [
        p.read_text(encoding="utf-8") for p in (REPO_ROOT / "assets").rglob("*.svg")
    ]
    joined = "\n".join(public_surface).lower()
    for secret_name in non_featured_private:
        assert secret_name.lower() not in joined, f"Unexpected private identifier leaked: {secret_name}"


def test_animated_drawer_headers_and_cyberpunk_scene_features() -> None:
    for mode in ("dark", "light"):
        moon = (REPO_ROOT / "assets" / f"drawer-oss-moon-{mode}.svg").read_text(encoding="utf-8")
        assert "moonDrift" in moon and "cloudDriftA" in moon and "8 PROJECTS" in moon
        assert "click to expand" not in moon and 'class="chev"' not in moon

        cyber_hdr = (REPO_ROOT / "assets" / f"drawer-private-cyber-{mode}.svg").read_text(encoding="utf-8")
        assert "cyberRain" in cyber_hdr and "cyberWin" in cyber_hdr and "2 PRIVATE" in cyber_hdr
        assert "click to expand" not in cyber_hdr and 'class="chev"' not in cyber_hdr

        snake_hdr = (REPO_ROOT / "assets" / f"drawer-snake-neon-{mode}.svg").read_text(encoding="utf-8")
        assert "snakeRun" in snake_hdr and "TOKYO NIGHT" in snake_hdr
        assert "click to expand" not in snake_hdr and 'class="chev"' not in snake_hdr

        cards_edge = [
            {
                "slug": "priv-a",
                "title": 'App<&>"One',
                "badge_accent": "tertiary",
                "desc_lines": ("Line <1>", "Line &2", 'Line "3"'),
                "pills": ["Python"],
                "commits": 0,
            },
            {
                "slug": "priv-b",
                "title": "relay-Ai-automation-browser",
                "badge_accent": "primary",
                "desc_lines": ("A", "B", "C"),
                "pills": ["Python", "LLMs"],
                "commits": 1234,
            },
        ]
        scene = generate_private_showcase.render_private_cyber_scene_svg(cards_edge, mode)
        root = ET.fromstring(scene)
        assert root.attrib.get("role") == "img"
        assert "@media (prefers-reduced-motion: reduce)" in scene
        assert "cyberRain" in scene and "&#8599;" not in scene
        assert "&lt;&amp;&gt;&quot;One" in scene
        assert ">PRIVATE<" in scene
        assert "PRIVATE · 1,234 COMMITS" in scene

        cards_one = [
            {
                "slug": "priv-c",
                "title": "SingleCommitApp",
                "badge_accent": "primary",
                "desc_lines": ("One", "Two", "Three"),
                "pills": ["Go"],
                "commits": 1,
            }
        ]
        scene_one = generate_private_showcase.render_private_cyber_scene_svg(cards_one, mode)
        ET.fromstring(scene_one)
        assert "PRIVATE · 1 COMMIT<" in scene_one


def test_top_langs_include_private_and_workflow_and_3d_config() -> None:
    viewer_payload = {
        "data": {
            "viewer": {
                "repositories": {
                    "pageInfo": {"hasNextPage": False, "endCursor": None},
                    "nodes": [
                        {
                            "name": "RohaibRazzaq",
                            "isPrivate": False,
                            "languages": {"edges": [{"size": 99999, "node": {"name": "Python"}}]},
                        },
                        {
                            "name": "priv-core",
                            "isPrivate": True,
                            "languages": {
                                "edges": [
                                    {"size": 700, "node": {"name": "Dart"}},
                                    {"size": 300, "node": {"name": "PLpgSQL"}},
                                ]
                            },
                        },
                    ],
                }
            }
        }
    }
    with patch("urllib.request.urlopen", side_effect=_fake_urlopen(viewer_payload)):
        shares, count = generate_top_langs.fetch_language_totals("tok", include_private=True)

    assert count == 1
    assert [name for name, _ in shares] == ["Dart", "PLpgSQL"]
    svg = generate_top_langs.render_top_langs_svg(shares, count, "dark", include_private=True)
    root = ET.fromstring(svg)
    assert "ALL REPOS" in svg
    assert root.attrib.get("aria-label") == "Top Languages across public and private repositories"

    workflow_text = (REPO_ROOT / ".github" / "workflows" / "top-langs.yml").read_text(encoding="utf-8")
    assert "PROFILE_STATS_TOKEN" in workflow_text
    assert 'if [ -z "$PROFILE_STATS_TOKEN" ]' in workflow_text

    # Validate Tokyo Night 3D Contribution Skyline config & workflow
    settings_path = REPO_ROOT / ".github" / "profile-3d-settings.json"
    settings = json.loads(settings_path.read_text(encoding="utf-8"))
    assert isinstance(settings, list) and len(settings) == 2
    assert {entry["fileName"] for entry in settings} == {
        "profile-tokyo-night-dark.svg",
        "profile-tokyo-night-light.svg",
    }
    wf_3d = (REPO_ROOT / ".github" / "workflows" / "profile-3d.yml").read_text(encoding="utf-8")
    assert ".github/profile-3d-settings.json" in wf_3d
    assert "yoshi389111/github-profile-3d-contrib@latest" in wf_3d
