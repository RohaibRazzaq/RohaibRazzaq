"""Adversarial verification suite for RohaibRazzaq profile SVGs, scripts, and README."""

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
    "assets/footer-dark.svg",
    "assets/footer-light.svg",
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
    "assets/cards/priv-saferweb-automation-dark.svg",
    "assets/cards/priv-saferweb-automation-light.svg",
    "assets/cards/priv-relay-ai-browser-dark.svg",
    "assets/cards/priv-relay-ai-browser-light.svg",
]


def _fake_urlopen(payload: dict):
    raw = json.dumps(payload).encode("utf-8")

    class _Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            self.close()

    return lambda *_args, **_kwargs: _Resp(raw)


def test_all_28_svgs_exist_parse_and_respect_reduced_motion() -> None:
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


def test_card_pills_stay_clear_of_corner_arrow() -> None:
    for card_path in sorted((REPO_ROOT / "assets" / "cards").glob("*.svg")):
        root = ET.fromstring(card_path.read_text(encoding="utf-8"))
        for elem in root.iter():
            if elem.tag.endswith("rect") and elem.attrib.get("y") == "148":
                right_edge = float(elem.attrib["x"]) + float(elem.attrib["width"])
                assert right_edge < 378.0, (
                    f"Pill overflow in {card_path.name}: right={right_edge:.1f} >= 378"
                )


def test_palette_pill_overflow_raises_value_error() -> None:
    with pytest.raises(ValueError, match="exceeding max_right"):
        palette.render_pills(
            ["VeryLongTechnologyNameOne", "VeryLongTechnologyNameTwo", "AnotherExtraLongTag"],
            palette.PALETTES["dark"],
        )


def test_oss_card_handles_zero_open_merged_private_own_and_escaping(tmp_path: Path) -> None:
    # 0 PRs fallback
    for mode in ("dark", "light"):
        svg_empty = generate_oss_card.render_oss_svg([], [], mode)
        ET.fromstring(svg_empty)
        assert "ACTIVE CONTRIBUTOR" in svg_empty

    # Mock GraphQL with private repo, own repo, open + merged, and XSS characters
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


def test_readme_assets_dual_themes_and_zero_reference_leftovers() -> None:
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")

    for rel in re.findall(r"\./assets/[A-Za-z0-9_./-]+\.svg", readme):
        assert (REPO_ROOT / rel.lstrip("./")).exists(), f"Missing README asset: {rel}"

    pictures = re.findall(r"<picture>[\s\S]*?</picture>", readme)
    assert len(pictures) >= 12
    for idx, pic in enumerate(pictures, start=1):
        assert 'prefers-color-scheme: dark' in pic, f"<picture> #{idx} missing dark source"
        assert 'prefers-color-scheme: light' in pic, f"<picture> #{idx} missing light source"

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
            eyebrow="A & B",
            badge_accent="primary",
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
            eyebrow="MOBILE",
            badge_accent="secondary",
            desc_lines=("One", "Two", "Three"),
            pills=["Dart"],
            commits=1,
            mode=mode,
        )
        ET.fromstring(card_one)
        assert "PRIVATE · 1 COMMIT<" in card_one


def test_private_cards_layout_no_404_links_and_privacy_isolation() -> None:
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    assert re.search(r"<a\b[^>]*>[\s\S]*?priv-[\s\S]*?</a>", readme) is None, (
        "Private showcase cards must not be wrapped in clickable links"
    )

    for priv_svg in sorted((REPO_ROOT / "assets" / "cards").glob("priv-*.svg")):
        text = priv_svg.read_text(encoding="utf-8")
        assert "&#8599;" not in text, f"Private card {priv_svg.name} should not show external link arrow"
        root = ET.fromstring(text)
        # Ensure top-right commit pill stays cleanly right of the eyebrow
        pill_rects = [
            e
            for e in root.iter()
            if e.tag.endswith("rect") and e.attrib.get("y") == "17" and e.attrib.get("height") == "19"
        ]
        assert len(pill_rects) == 1
        assert float(pill_rects[0].attrib["x"]) > 180.0

        if "relay-ai-browser" in priv_svg.name:
            title_elems = [
                e
                for e in root.iter()
                if e.tag.endswith("text") and e.attrib.get("y") == "61"
            ]
            assert len(title_elems) == 1
            assert float(title_elems[0].attrib["font-size"]) <= 18.0

    # Ensure unapproved private repo names and collaborator handles are never leaked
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


def test_top_langs_include_private_and_workflow_guard() -> None:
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
