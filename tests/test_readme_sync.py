"""Regression tests for scripts/readme_sync.py (SEO/GEO blocks & two-writer isolation)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import readme_sync as rs

SAMPLE_GH = {
    "followers": 87, "repos": 48, "commits": 2536, "priv": 2359, "total": 5104,
    "merged_all": 62, "merged_30": 5, "upstream": 60, "merged_tp": 46,
    "tp": [
        ("xiufengsun/TokenTracker", {"prs": 42, "patches": 55}),
        ("mansicer/MaaPilot", {"prs": 2, "patches": 4}),
    ],
    "langs": [("JavaScript", 53.5), ("Python", 29.1), ("Swift", 6.4)],
}

SAMPLE_TS = {
    "updated": "2026-12-08", "period_start": "2026-03",
    "total_tokens": 82_100_000_000, "total_cost": 17409.0, "calls": 541400,
    "peak_day": "2026-08-05", "peak_day_tokens": 3_300_000_000, "today_tokens": 170_000_000,
    "stats": {"input": 6_000_000_000, "output": 360_000_000, "cached": 75_600_000_000, "cc": 160_000_000},
    "n_tools": 12, "n_models": 79,
    "top_tools": [["ZCode", 40_500_000_000, 49.32], ["DeepSeek Harness", 33_600_000, 0.04]],
    "top_models": [["GLM-5.3 Flash", 32_100_000_000, 39.11]],
}

SKELETON = """# Acfufu
<!-- PROFILE_CARD:START -->
<!-- PROFILE_CARD:END -->
<!-- RECENT_PROJECTS:START -->
<!-- RECENT_PROJECTS:END -->
<!-- OSS_SUMMARY:START -->
<!-- OSS_SUMMARY:END -->
<!-- SELECTED_PRS:START -->
<!-- SELECTED_PRS:END -->
<!-- TOKEN_SECTION:START -->
<!-- TOKEN_SECTION:END -->
<!-- WALL:START -->
- **[@Acfufu](https://github.com/Acfufu)**: original *(Sep 7)*
<!-- WALL:END -->
"""


class ReadmeSyncTests(unittest.TestCase):
    def test_replace_block_is_idempotent_on_empty_and_populated(self):
        once = rs.replace_block(SKELETON, "OSS_SUMMARY", "hello")
        self.assertIn("<!-- OSS_SUMMARY:START -->\nhello\n<!-- OSS_SUMMARY:END -->", once)
        twice = rs.replace_block(once, "OSS_SUMMARY", "world")
        self.assertIn("<!-- OSS_SUMMARY:START -->\nworld\n<!-- OSS_SUMMARY:END -->", twice)
        self.assertNotIn("hello", twice)

    def test_two_writer_isolation(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            en, zh = p / "README.md", p / "README.zh-CN.md"
            wall_file = p / "wall.json"
            en.write_text(SKELETON)
            zh.write_text(SKELETON)
            wall_file.write_text(json.dumps([
                {"user": "Acfufu", "msg": "wall initialized", "date": "Sep 7"},
                {"user": "alice", "msg": "nice cards", "date": "Dec 8"},
            ]))
            with mock.patch.object(rs, "README_EN", en), \
                 mock.patch.object(rs, "README_ZH", zh), \
                 mock.patch.object(rs, "WALL_FILE", wall_file), \
                 mock.patch.object(rs, "load_recent_repos", return_value=rs.FALLBACK_RECENT_REPOS), \
                 mock.patch.object(rs, "load_selected_prs", return_value=rs.FALLBACK_SELECTED_PRS):
                rs.sync_daemon_blocks(version="12345", refresh_recent=False,
                                      token_summary=SAMPLE_TS, gh_stats=SAMPLE_GH)
                en_after_daemon = en.read_text()
                zh_after_daemon = zh.read_text()
                # Daemon updated upper/middle blocks and ?v= but left WALL untouched
                self.assertIn("assets/profile-dark.svg?v=12345", en_after_daemon)
                self.assertIn("82.1B tokens", en_after_daemon)
                self.assertIn("\\$17.4K", en_after_daemon)
                self.assertIn("0.04%", en_after_daemon)  # sub-0.1% share stays accurate
                self.assertIn("dsh-wiki", en_after_daemon)
                self.assertIn("OrbitOS #222", en_after_daemon)
                self.assertIn("已合并", zh_after_daemon)
                self.assertIn("original *(Sep 7)*", en_after_daemon)

                # Preserving ?v= when version=None updates content without bumping image query
                rs.sync_daemon_blocks(version=None, refresh_recent=False,
                                      token_summary=SAMPLE_TS, gh_stats=SAMPLE_GH)
                self.assertIn("assets/profile-dark.svg?v=12345", en.read_text())

                # Wall CI updates ONLY WALL and leaves ?v= and upper blocks intact
                rs.sync_wall_only()
                en_after_wall = en.read_text()
                self.assertIn("assets/profile-dark.svg?v=12345", en_after_wall)
                self.assertIn("OrbitOS #222", en_after_wall)
                self.assertIn("**[@alice](https://github.com/alice)**: nice cards", en_after_wall)
                self.assertNotIn("original *(Sep 7)*", en_after_wall)

    def test_recent_projects_excludes_featured_and_noise(self):
        fake_api = [
            {"name": "zcode-prism", "fork": False, "archived": False, "private": False,
             "html_url": "u", "language": "JavaScript", "pushed_at": "2026-12-07T00:00:00Z", "description": "d"},
            {"name": "Acfufu", "fork": False, "archived": False, "private": False,
             "html_url": "u", "language": "Python", "pushed_at": "2026-12-07T00:00:00Z", "description": "d"},
            {"name": "some-fork", "fork": True, "archived": False, "private": False,
             "html_url": "u", "language": "Go", "pushed_at": "2026-12-07T00:00:00Z", "description": "d"},
            {"name": "dsh-wiki", "fork": False, "archived": False, "private": False,
             "html_url": "https://github.com/Acfufu/dsh-wiki", "language": "HTML",
             "pushed_at": "2026-11-10T00:00:00Z", "description": "wiki"},
        ]
        class FakeResp:
            def __enter__(self): return self
            def __exit__(self, *a): pass
            def read(self): return json.dumps(fake_api).encode()
        with mock.patch.object(rs, "_gh_token", return_value=None), \
             mock.patch.object(rs.urllib.request, "urlopen", return_value=FakeResp()):
            got = rs.fetch_recent_repos(limit=3)
        self.assertEqual([r["name"] for r in got], ["dsh-wiki"])

    def test_select_prs_filters_noise_sorts_by_merged_at_and_diversifies_repos(self):
        merged_raw = [
            {"repository_url": "https://api.github.com/repos/Acfufu/lazyzcode", "number": 33,
             "html_url": "https://github.com/Acfufu/lazyzcode/pull/33", "state": "closed",
             "title": "self pr", "pull_request": {"merged_at": "2026-12-09T10:00:00Z"}},
            {"repository_url": "https://api.github.com/repos/xiufengsun/TokenTracker", "number": 889,
             "html_url": "https://github.com/xiufengsun/TokenTracker/pull/889", "state": "closed",
             "title": "older merged commented later", "pull_request": {"merged_at": "2026-10-27T02:00:00Z"}},
            {"repository_url": "https://api.github.com/repos/codehubbers/OrbitOS", "number": 222,
             "html_url": "https://github.com/codehubbers/OrbitOS/pull/222", "state": "closed",
             "title": "theme auth", "pull_request": {"merged_at": "2026-12-09T06:56:00Z"}},
            {"repository_url": "https://api.github.com/repos/codehubbers/OrbitOS", "number": 224,
             "html_url": "https://github.com/codehubbers/OrbitOS/pull/224", "state": "closed",
             "title": "docs sync", "pull_request": {"merged_at": "2026-12-09T02:48:00Z"}},
            {"repository_url": "https://api.github.com/repos/banbanzhige/zeqi", "number": 15,
             "html_url": "https://github.com/banbanzhige/zeqi/pull/15", "state": "closed",
             "title": "skills", "pull_request": {"merged_at": "2026-12-09T05:22:00Z"}},
            {"repository_url": "https://api.github.com/repos/xiufengsun/TokenTracker", "number": 901,
             "html_url": "https://github.com/xiufengsun/TokenTracker/pull/901", "state": "closed",
             "title": "silent start", "pull_request": {"merged_at": "2026-11-29T01:02:00Z"}},
        ]
        open_raw = [
            {"repository_url": "https://api.github.com/repos/abhisheknaiidu/awesome-github-profile-readme",
             "number": 1878, "html_url": "https://github.com/abhisheknaiidu/awesome-github-profile-readme/pull/1878",
             "state": "open", "title": "Add Acfufu", "updated_at": "2026-12-09T12:00:00Z", "pull_request": {}},
            {"repository_url": "https://api.github.com/repos/Javis603/tokscale", "number": 28,
             "html_url": "https://github.com/Javis603/tokscale/pull/28", "state": "open",
             "title": "workbuddy-ai", "updated_at": "2026-12-09T08:00:00Z", "pull_request": {}},
        ]
        picked = rs.select_prs(merged_raw, open_raw, merged_limit=4, open_limit=2)
        self.assertEqual(
            [(p["short"], p["number"], p["state"]) for p in picked],
            [
                ("OrbitOS", 222, "MERGED"),
                ("zeqi", 15, "MERGED"),
                ("TokenTracker", 901, "MERGED"),  # 901 chosen over 889 (newer merged_at)
                ("OrbitOS", 224, "MERGED"),       # fills 4th merged slot after distinct repos
                ("tokscale", 28, "OPEN"),
                ("TokenTracker", 889, "MERGED"),  # fills 6th total slot when only 1 valid open PR
            ],
        )

    def test_render_selected_prs_falls_back_to_cleaned_title_for_new_prs(self):
        prs = [
            {"repo": "codehubbers/OrbitOS", "short": "OrbitOS", "number": 222,
             "url": "https://github.com/codehubbers/OrbitOS/pull/222", "state": "MERGED",
             "title": "ignored when blurb exists"},
            {"repo": "org/new-repo", "short": "new-repo", "number": 7,
             "url": "https://github.com/org/new-repo/pull/7", "state": "OPEN",
             "title": "feat: add A | B support"},
        ]
        en = rs.render_selected_prs(prs, zh=False)
        zh = rs.render_selected_prs(prs, zh=True)
        self.assertIn("[OrbitOS #222](https://github.com/codehubbers/OrbitOS/pull/222)** · `MERGED` — Theme the auth", en)
        self.assertIn("[new-repo #7](https://github.com/org/new-repo/pull/7)** · `OPEN` — feat: add A \\| B support", en)
        self.assertIn("`已合并` — 将登录表单配色接入主题变量", zh)
        self.assertIn("`开放中` — feat: add A \\| B support", zh)


if __name__ == "__main__":
    unittest.main()
