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

from scripts import generate_oss_card, generate_top_langs, palette

EXPECTED_SVGS = [
    "assets/hero-dark.svg",
    "assets/hero-light.svg",
    "assets/footer-dark.svg",
    "assets/footer-light.svg",
    "assets/top-langs-dark.svg",
    "assets/top-langs-light.svg",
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
]


def _fake_urlopen(payload: dict):
    raw = json.dumps(payload).encode("utf-8")

    class _Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            self.close()

    return lambda *_args, **_kwargs: _Resp(raw)


def test_all_18_svgs_exist_parse_and_respect_reduced_motion() -> None:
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
