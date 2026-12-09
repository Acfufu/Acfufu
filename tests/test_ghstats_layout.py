"""Regression tests for the unified compact profile card layout and copy."""
import copy
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import gen_acfufu_card as card

SVG_NS = "{http://www.w3.org/2000/svg}"
RIGHT_W = card.RIGHT - card.RX  # 466px right-column content width

FOUR_REPO_STATS = {
    **copy.deepcopy(card.FALLBACK_STATS),
    "contributed": 4,
    "merged_tp": 44,
    "upstream": 56,
    "tp": [
        ("xiufengsun/TokenTracker", {"prs": 41, "patches": 54}),
        ("Javis603/token-monitor", {"prs": 1, "patches": 1}),
        ("mansicer/MaaPilot", {"prs": 1, "patches": 1}),
        ("openchamber/openchamber", {"prs": 1, "patches": 0}),
    ],
    "langs": [
        ("JavaScript", 48.0),
        ("Python", 32.3),
        ("Swift", 7.2),
        ("Rust", 6.5),
        ("Go", 5.3),
        ("Other", 0.7),
    ],
}

LONG_LANG_STATS = {
    **copy.deepcopy(FOUR_REPO_STATS),
    "langs": [
        ("Objective-C++", 28.0),
        ("TypeScript", 24.0),
        ("JavaScript", 18.0),
        ("PowerShell", 14.0),
        ("WebAssembly", 10.0),
        ("Dockerfile", 6.0),
    ],
}


def build_svg(stats, theme="dark", zh=False):
    original = card.load_gh_stats
    card.load_gh_stats = lambda: stats
    try:
        return card.build(theme, zh, slot="day", tier="calm")
    finally:
        card.load_gh_stats = original


def has_class(el, name):
    return name in (el.get("class") or "").split()


def legend_elements(root):
    return [el for el in root.iter(f"{SVG_NS}text") if has_class(el, "lgn")]


class GhStatsLayoutTests(unittest.TestCase):
    def test_unified_card_dimensions_and_clean_copy(self):
        for zh in (False, True):
            with self.subTest(zh=zh):
                svg = build_svg(FOUR_REPO_STATS, zh=zh)
                root = ET.fromstring(svg)
                self.assertEqual(root.get("viewBox"), f"0 0 {card.W} {card.H}")
                self.assertLessEqual(card.H, 400)
                self.assertIn("acfufu@github", svg)
                self.assertNotIn("farrell-z", svg)
                self.assertNotIn("codex v1 atlas", svg)
                self.assertNotIn("~/.codex/pets/", svg)
                self.assertIn("@codefufuai", svg)

    def test_legend_and_divider_never_collide_across_repo_counts(self):
        for n_repos in (1, 2, 3, 4):
            stats = copy.deepcopy(FOUR_REPO_STATS)
            stats["tp"] = stats["tp"][:n_repos]
            shown_n = min(n_repos, card.TP_MAX)
            for zh in (False, True):
                with self.subTest(n_repos=n_repos, zh=zh):
                    root = ET.fromstring(build_svg(stats, zh=zh))
                    lg_els = legend_elements(root)
                    ys = sorted({float(el.get("y")) for el in lg_els})
                    self.assertGreaterEqual(len(ys), 1)
                    self.assertLessEqual(len(ys), 2)
                    # Bottom legend row stays anchored at LG_BOTTOM (372).
                    self.assertEqual(max(ys), card.LG_BOTTOM)
                    # Horizontal divider sits cleanly below tp_foot.
                    h_lines = [
                        float(el.get("y1"))
                        for el in root.iter(f"{SVG_NS}line")
                        if el.get("x1") == str(card.RX) and el.get("x2") == str(card.RIGHT)
                    ]
                    self.assertEqual(len(h_lines), 1)
                    tp_foot_y = 224 + (shown_n - 1) * card.TP_STEP + 23
                    self.assertGreaterEqual(h_lines[0] - tp_foot_y, 14)

    def test_four_repos_shows_all_six_languages_without_fold(self):
        for zh in (False, True):
            with self.subTest(zh=zh):
                root = ET.fromstring(build_svg(FOUR_REPO_STATS, zh=zh))
                names = [el.text for el in legend_elements(root)]
                self.assertEqual(
                    names, ["JavaScript", "Python", "Swift", "Rust", "Go", "Other"]
                )

    def test_extreme_long_language_names_fold_to_two_rows_without_overlap(self):
        for zh in (False, True):
            with self.subTest(zh=zh):
                root = ET.fromstring(build_svg(LONG_LANG_STATS, zh=zh))
                ys = sorted({float(el.get("y")) for el in legend_elements(root)})
                self.assertLessEqual(len(ys), 2)
                self.assertEqual(max(ys), card.LG_BOTTOM)
                for el in legend_elements(root):
                    x = float(el.get("x"))
                    txt = "".join(el.itertext())
                    self.assertLessEqual(x + card._text_px(txt, 7.2), card.RIGHT + 4)

    def test_tp_foot_never_overflows_right_column(self):
        heavy_tp = [
            ("org/TokenTracker", {"prs": 41, "patches": 54}),
            ("org/token-monitor", {"prs": 1, "patches": 1}),
            ("org/MaaPilot", {"prs": 1, "patches": 1}),
            ("org/very-long-upstream-repo", {"prs": 1, "patches": 3}),
        ]
        for lang in ("en", "zh"):
            for count in (2, 3, 4):
                with self.subTest(lang=lang, count=count):
                    shown, fold = heavy_tp[:card.TP_MAX], heavy_tp[card.TP_MAX:count]
                    foot = card.fit_tp_foot(RIGHT_W, shown[:count], fold, card.STR[lang])
                    self.assertLessEqual(card._text_px(foot, 6.6), RIGHT_W)

    def test_fetch_all_merged_pr_urls_paginates_past_100(self):
        from unittest import mock
        page1 = {"total_count": 105, "items": [{"repository_url": f"https://api.github.com/repos/o/r{i}"} for i in range(100)]}
        page2 = {"total_count": 105, "items": [{"repository_url": f"https://api.github.com/repos/o/r{i}"} for i in range(100, 105)]}
        calls = []

        def fake_api(path=None, query=None):
            calls.append(path)
            return page1 if path.endswith("&page=1") else page2

        with mock.patch.object(card, "_gh_api", side_effect=fake_api):
            urls = card._fetch_all_merged_pr_urls()
        self.assertEqual(len(urls), 105)
        self.assertEqual(len(calls), 2)

    def test_normalize_gh_stats_tie_breaks_deterministically(self):
        raw = {
            "followers": 1, "repos": 1, "stars": 0, "commits": 10, "priv": 0, "total": 10,
            "merged_all": 4, "merged_30": 4, "issues_all": 0,
            "byrepo": [
                ("org/zeqi", "org", "Python", 4),
                ("org/MaaPilot", "org", "Python", 4),
            ],
            "merged_pr_urls": [
                "https://api.github.com/repos/org/zeqi",
                "https://api.github.com/repos/org/zeqi",
                "https://api.github.com/repos/org/MaaPilot",
                "https://api.github.com/repos/org/MaaPilot",
            ],
        }
        st = card.normalize_gh_stats(raw)
        self.assertEqual([k for k, _ in st["tp"]], ["org/MaaPilot", "org/zeqi"])


if __name__ == "__main__":
    unittest.main()
