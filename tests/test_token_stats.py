"""Regression tests for token-stats.py (Magpie ledger source & SVG generation).

Zero third-party deps (unittest only), consistent with the script's no-dependency design.
Pure functions are tested directly; gateway HTTP / file boundaries are patched with mocks.
"""
import datetime
import importlib.util
import json
import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from unittest import mock

# token-stats.py (hyphen) is not a valid module name — load by file path.
_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location(
    "token_stats", os.path.join(os.path.dirname(_HERE), "token-stats.py"))
token_stats = importlib.util.module_from_spec(_SPEC)
_sys_argv = sys.argv
sys.argv = ["token-stats.py"]  # argparse only touches argv inside main(); keep import side-effect free
_SPEC.loader.exec_module(token_stats)
sys.argv = _sys_argv


class TestFmtTokens(unittest.TestCase):
    def test_scales(self):
        self.assertEqual(token_stats.fmt_tokens(1.5e9), "1.5B")
        self.assertEqual(token_stats.fmt_tokens(2_300_000), "2.3M")
        self.assertEqual(token_stats.fmt_tokens(5_000), "5K")
        self.assertEqual(token_stats.fmt_tokens(999), "999")

    def test_carry_boundaries(self):
        # 999999 不显示 "1000K"，进位为 1.0M
        self.assertEqual(token_stats.fmt_tokens(999_499), "999K")
        self.assertEqual(token_stats.fmt_tokens(999_500), "1.0M")
        self.assertEqual(token_stats.fmt_tokens(999_499_999), "999.5M")
        self.assertEqual(token_stats.fmt_tokens(1_000), "1K")


class TestEsc(unittest.TestCase):
    def test_escapes_xml_chars(self):
        self.assertEqual(token_stats.esc('<a & b > c'), '&lt;a &amp; b &gt; c')
        self.assertEqual(token_stats.esc("plain"), "plain")


class TestAddrToUrl(unittest.TestCase):
    def test_wildcard_and_explicit_addresses(self):
        self.assertEqual(token_stats._addr_to_url("[::]:3425"), "http://127.0.0.1:3425")
        self.assertEqual(token_stats._addr_to_url("0.0.0.0:3425"), "http://127.0.0.1:3425")
        self.assertEqual(token_stats._addr_to_url(":4100"), "http://127.0.0.1:4100")
        self.assertEqual(token_stats._addr_to_url("127.0.0.1:3425"), "http://127.0.0.1:3425")
        self.assertEqual(token_stats._addr_to_url("http://127.0.0.1:9999/"), "http://127.0.0.1:9999")
        self.assertEqual(token_stats._addr_to_url(""), token_stats.MAGPIE_DEFAULT_URL)

    def test_base_url_priority(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump({"addr": "[::]:4321"}, f)
            gw_path = f.name
        try:
            with mock.patch.object(token_stats, "MAGPIE_GATEWAY_FILE", gw_path), \
                 mock.patch.dict(os.environ, {}, clear=False):
                os.environ.pop("MAGPIE_ADDR", None)
                self.assertEqual(token_stats._magpie_base_url(), "http://127.0.0.1:4321")
            with mock.patch.object(token_stats, "MAGPIE_GATEWAY_FILE", gw_path), \
                 mock.patch.dict(os.environ, {"MAGPIE_ADDR": ":5555"}):
                self.assertEqual(token_stats._magpie_base_url(), "http://127.0.0.1:5555")
        finally:
            os.unlink(gw_path)


class TestAgentDispAndColors(unittest.TestCase):
    def test_idempotent_display_names(self):
        for raw, want in (("zcode", "ZCode"), ("claude", "Claude Code"),
                          ("opencode", "OpenCode"), ("qoder", "Qoder"),
                          ("workbuddy", "WorkBuddy"), ("dsh", "DeepSeek Harness")):
            got = token_stats._agent_disp(raw)
            self.assertEqual(got, want)
            self.assertEqual(token_stats._agent_disp(got), want)

    def test_fallback_for_unknown_agent_id(self):
        self.assertEqual(token_stats._agent_disp("kimi", "Kimi Code"), "Kimi Code")
        self.assertEqual(token_stats._agent_disp("custom"), "Custom")

    def test_top_agents_have_distinct_non_gray_colors(self):
        other = token_stats.AGENT_COLORS["other"]
        for name in ("ZCode", "Codex", "OpenCode", "Claude Code", "Qoder", "WorkBuddy"):
            c = token_stats.AGENT_COLORS.get(name.lower())
            self.assertIsNotNone(c, f"missing color for {name}")
            self.assertNotEqual(c, other, f"{name} collides with Other gray")


class TestAllTokensAndModelCanon(unittest.TestCase):
    def test_all_tokens_excludes_reasoning_and_clamps_bad_values(self):
        self.assertEqual(
            token_stats._all_tokens({
                "input": 100, "output": 50, "cache_read": 800,
                "cache_write": 20, "reasoning": 30,
            }),
            970,  # reasoning 已含在 output 内，不重复叠加
        )
        self.assertEqual(
            token_stats._all_tokens({
                "input": "bad", "output": True, "cache_read": -10,
                "cache_write": float("nan"),
            }),
            0,
        )

    def test_model_canon_strips_prefixes_and_handles_non_string(self):
        self.assertEqual(token_stats.model_canon("deepseek/deepseek-v4.1-flash"), "deepseek-v4.1-flash")
        self.assertEqual(token_stats.model_canon("zai_glm-5.3-flash"), "glm-5.3-flash")
        self.assertEqual(token_stats.model_canon("zaicoding_GLM-5.3"), "GLM-5.3")
        self.assertEqual(token_stats.model_canon(123), "123")
        self.assertEqual(token_stats.model_canon(None), "unknown")
        self.assertEqual(token_stats.model_canon(""), "unknown")


class TestSnakeRoute(unittest.TestCase):
    def test_empty_board_returns_none(self):
        self.assertIsNone(token_stats.plan_snake_route({}))

    def test_only_food_cells_are_eaten(self):
        cells = {(c, r): 1 for c in range(3) for r in range(3)}
        route, eats, growth, pops, left = token_stats.plan_snake_route(cells)
        self.assertEqual(left, 0)                        # 全清
        self.assertEqual({cr for _, cr in eats}, set(cells))
        self.assertEqual(len(eats), len(cells))
        self.assertTrue(all(cr in cells for cr in route))


class TestLoadMagpie(unittest.TestCase):
    def test_day_bucket_single_call_filters_noise_and_merges_models(self):
        payload = {
            "calls": 120, "input": 1000, "output": 200, "cache_read": 8000,
            "cache_write": 100, "reasoning": 80, "cost": 12.5,
            "bucket": "day",
            "series": [
                {"time": "2026-11-01T00:00:00+08:00", "input": 400, "output": 100, "cache_read": 3000, "cache_write": 0},
                {"time": "2026-11-02T00:00:00+08:00", "input": 600, "output": 100, "cache_read": 5000, "cache_write": 100},
            ],
            "by": {
                "agent": [
                    {"id": "zcode", "name": "ZCode", "input": 700, "output": 100, "cache_read": 6000, "cache_write": 100},
                    {"id": "qoder", "name": "Qoder", "input": 290, "output": 95, "cache_read": 2000, "cache_write": 0},
                    {"id": "magpie", "name": "magpie", "input": 5, "output": 3, "cache_read": 0, "cache_write": 0},
                    {"id": "curl", "name": "curl", "input": 5, "output": 2, "cache_read": 0, "cache_write": 0},
                    {"id": "Go-http-client", "name": "Go-http-client", "input": 0, "output": 0, "cache_read": 0, "cache_write": 0},
                ],
                "model": [
                    {"id": "deepseek/deepseek-v4.1-flash", "input": 500, "output": 100, "cache_read": 4000, "cache_write": 0},
                    {"id": "deepseek-v4.1-flash", "input": 200, "output": 50, "cache_read": 2000, "cache_write": 0},
                    {"id": "zai_glm-5.3-flash", "input": 300, "output": 50, "cache_read": 2000, "cache_write": 100},
                ],
            },
        }
        with mock.patch.object(token_stats, "_magpie_base_url", return_value="http://127.0.0.1:3425"), \
             mock.patch.object(token_stats, "_magpie_get", return_value=payload) as mget:
            r = token_stats.load_magpie(today=datetime.date(2026, 11, 2))
        self.assertEqual(mget.call_count, 1)
        self.assertEqual(r["total_tokens"], 9300)
        self.assertEqual(r["cost"], 12.5)
        self.assertEqual(r["calls"], 120)
        self.assertEqual(r["by_agent"], {"ZCode": 6900, "Qoder": 2385})
        self.assertEqual(r["by_model"], {"deepseek-v4.1-flash": 6850, "glm-5.3-flash": 2450})
        self.assertEqual(r["period_start"], "2026-11-01")
        self.assertEqual(r["peak_day"], "2026-11-02")
        self.assertEqual(r["peak_day_tokens"], 5800)

    def test_week_bucket_chunks_60d_and_sums_single_day_hour_bucket(self):
        summary = {
            "calls": 10, "input": 100, "output": 0, "cache_read": 0, "cache_write": 0,
            "cost": 1.0, "bucket": "week",
            "series": [{"time": "2026-09-01T00:00:00+08:00", "input": 100, "output": 0, "cache_read": 0, "cache_write": 0}],
            "by": {"agent": [], "model": []},
        }
        # 2026-09-01 .. 2026-10-31 是 61 天：分两段 09-01..10-30（60 天 day）+ 10-31..10-31（1 天 hour）
        chunk1 = {
            "bucket": "day",
            "series": [{"time": "2026-09-10T00:00:00+08:00", "input": 60, "output": 0, "cache_read": 0, "cache_write": 0}],
        }
        chunk2 = {
            "bucket": "hour",
            "series": [
                {"time": "2026-10-31T08:00:00+08:00", "input": 15, "output": 0, "cache_read": 0, "cache_write": 0},
                {"time": "2026-10-31T09:00:00+08:00", "input": 25, "output": 0, "cache_read": 0, "cache_write": 0},
            ],
        }
        seen_periods = []

        def fake_get(_base, _path, params=None):
            p = (params or {}).get("period")
            seen_periods.append(p)
            if p == "all":
                return summary
            if p == "2026-09-01..2026-10-30":
                return chunk1
            if p == "2026-10-31..2026-10-31":
                return chunk2
            raise AssertionError(f"unexpected period {p}")

        with mock.patch.object(token_stats, "_magpie_base_url", return_value="http://127.0.0.1:3425"), \
             mock.patch.object(token_stats, "_magpie_get", side_effect=fake_get):
            r = token_stats.load_magpie(today=datetime.date(2026, 10, 31))
        self.assertEqual(seen_periods, ["all", "2026-09-01..2026-10-30", "2026-10-31..2026-10-31"])
        self.assertEqual(r["by_day"], {"2026-09-10": 60, "2026-10-31": 40})
        self.assertEqual(r["period_start"], "2026-09-10")
        self.assertEqual(r["peak_day"], "2026-09-10")

    def test_unreachable_gateway_returns_none(self):
        with mock.patch.object(token_stats, "_magpie_base_url", return_value="http://127.0.0.1:3425"), \
             mock.patch.object(token_stats, "_magpie_get", side_effect=OSError("connection refused")):
            self.assertIsNone(token_stats.load_magpie())


class TestZeroGuard(unittest.TestCase):
    def test_zero_data_detection(self):
        self.assertTrue(token_stats._zero_data({"total_tokens": 0, "daily": []}))
        self.assertFalse(token_stats._zero_data({"total_tokens": 0, "daily": [("2026-08-01", 5)]}))
        self.assertFalse(token_stats._zero_data({"total_tokens": 10, "daily": []}))
        self.assertTrue(token_stats._zero_data({"total_tokens": 0, "daily": [("2026-08-01", 0), ("2026-08-02", 0)]}))


class TestAggregate(unittest.TestCase):
    def test_magpie_path_merges_models_and_adds_legacy_cost(self):
        mp = {
            "total_tokens": 1000, "cost": 50.0, "calls": 10,
            "by_agent": {"opencode": 700, "claude": 300},
            "by_model": {"minimax-m2.7": 400, "MiniMax-M2.7": 600, "gpt-5.6": 0},
            "agent_models": {}, "period_start": "2026-08-01",
            "peak_day": "2026-08-01", "peak_day_tokens": 700,
            "input": 800, "output": 150, "cached": 50, "cc": 0,
            "by_day": {"2026-08-01": 700, "2026-08-02": 300},
        }
        with mock.patch.object(token_stats, "load_magpie", return_value=mp):
            r = token_stats.aggregate()
        self.assertEqual(r["total_tokens"], 1000)
        self.assertEqual(r["total_cost"], 50.0 + token_stats.LEGACY_EXPORT_COST)
        self.assertEqual(r["calls"], 10)
        self.assertEqual(r["by_agent"], {"OpenCode": 700, "Claude Code": 300})
        self.assertEqual(r["models"], [("MiniMax M2.7", 1000)])
        self.assertEqual(r["top_model"], "MiniMax M2.7")
        self.assertEqual(r["daily"], [("2026-08-01", 700), ("2026-08-02", 300)])
        self.assertEqual(r["stats"], {"input": 800, "output": 150, "cached": 50, "cc": 0})

    def test_offline_magpie_trips_zero_guard(self):
        with mock.patch.object(token_stats, "load_magpie", return_value=None):
            r = token_stats.aggregate()
        self.assertTrue(token_stats._zero_data(r))
        self.assertEqual(r["total_cost"], 0.0)


class TestSvg(unittest.TestCase):
    MIN_R = {
        "total_tokens": 123456, "total_cost": 1398.07, "calls": 54000,
        "by_agent": {"OpenCode": 80000, "Claude Code": 23456, "Qoder": 20000},
        "by_model": {"gpt-5.6": 100000},
        "models": [("GPT-5.6", 100000)],
        "period_start": "2026-03",
        "daily": [("2026-08-01", 50000), ("2026-08-02", 40000)],
        "stats": {"input": 80000, "output": 15000, "cached": 20000, "cc": 5000},
    }

    def _today_window(self):
        today = datetime.date.today()
        r = dict(self.MIN_R)
        r["daily"] = [(today.isoformat(), 50000), ((today - datetime.timedelta(days=1)).isoformat(), 40000)]
        return r

    def test_svg_card_well_formed_and_localized(self):
        for dark, zh, needles in (
            (True, False, ("AI token usage", "54K+ calls", "Magpie rates")),
            (False, False, ("AI token usage", "54K+ calls", "Magpie rates")),
            (True, True, ("AI Token 用量", "54K+ 次调用", "Magpie 官方定价")),
            (False, True, ("AI Token 用量", "54K+ 次调用", "Magpie 官方定价")),
        ):
            svg = token_stats.svg_card(self._today_window(), dark=dark, zh=zh)
            root = ET.fromstring(svg)
            self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
            for needle in needles:
                self.assertIn(needle, svg)
            self.assertIn("123K", svg)
            self.assertIn("$1.4K", svg)
            # 无 agent_models 时悬停不显示 "· 0 models" / "· 0 个模型"
            self.assertNotIn("0 models", svg)
            self.assertNotIn("0 个模型", svg)
            # Claude Code 与 Qoder 均拿到专属色
            self.assertIn("#51cf66", svg)
            self.assertIn("#f97316", svg)

    def test_empty_activity_keeps_legends_without_starting_a_snake(self):
        r = self._today_window()
        r["daily"] = []
        for dark in (True, False):
            root = ET.fromstring(token_stats.svg_card(r, dark=dark, live=False))
            text = " ".join(root.itertext())
            self.assertIn("BY TOOL", text)
            self.assertIn("TOP MODELS", text)
            self.assertIn("GPT-5.6", text)
            self.assertNotIn("READY", [e.text for e in root.iter()])
            self.assertEqual(root.get("width"), "960")

    def test_dark_light_palettes_differ(self):
        dark = token_stats.svg_card(self._today_window(), dark=True)
        light = token_stats.svg_card(self._today_window(), dark=False)
        self.assertNotEqual(dark, light)
        self.assertIn("#0a0e14", dark)   # 终端卡卡体（与画像卡同族）
        self.assertIn("#ffffff", light)

    def test_deep_compressed_layout_and_arcade_boot(self):
        r = self._today_window()
        for zh in (False, True):
            svg = token_stats.svg_card(r, dark=True, zh=zh)
            root = ET.fromstring(svg)
            height = int(root.get("height"))
            self.assertGreaterEqual(height, 450)
            self.assertLessEqual(height, 520)
            self.assertIn("acfufu@github", svg)
            self.assertNotIn("farrell-z", svg)
            self.assertNotIn("<polyline", svg)  # 30d trend chart retired
            self.assertIn("steps(1,end)", svg)
            self.assertIn("READY", svg)
            self.assertIn("50K", svg)  # Peak day annotation in TOKEN ACTIVITY header
            # Distinct captions for tools vs models
            if zh:
                self.assertIn("3 个工具", svg)
                self.assertIn("1 个模型", svg)
            else:
                self.assertIn("3 tools", svg)
                self.assertIn("1 models", svg)

    def test_write_token_summary_atomic(self):
        r = self._today_window()
        r["peak_day"] = "2026-08-05"
        r["peak_day_tokens"] = 50000
        with tempfile.TemporaryDirectory() as td:
            target = os.path.join(td, "token-summary.json")
            with mock.patch.object(token_stats, "TOKEN_SUMMARY_FILE", target):
                token_stats.write_token_summary(r)
            with open(target) as f:
                data = json.load(f)
            self.assertEqual(data["total_tokens"], 123456)
            self.assertEqual(data["calls"], 54000)
            self.assertEqual(data["n_tools"], 3)
            self.assertEqual(data["n_models"], 1)
            self.assertEqual(data["top_tools"][0][0], "OpenCode")


class TestGitSync(unittest.TestCase):
    def test_git_sync_commits_readme_only_updates_without_bumping_v(self):
        seen_versions = []
        cmds = []

        def fake_bump(ver=None):
            seen_versions.append(ver)

        def fake_run(cmd, **_kw):
            cmds.append(cmd)
            if cmd[:3] == ["git", "status", "--porcelain"]:
                paths = cmd[4:]
                # SVG pipe clean; README pipe becomes dirty after _bump_readme_cache_bust
                dirty = " M README.md\n" if "README.md" in paths and seen_versions else ""
                return mock.Mock(returncode=0, stdout=dirty)
            if cmd[:3] == ["git", "rev-list", "--count"]:
                return mock.Mock(returncode=0, stdout="0\n")
            return mock.Mock(returncode=0, stdout="")

        with mock.patch.object(token_stats, "_bump_readme_cache_bust", side_effect=fake_bump), \
             mock.patch.object(token_stats.subprocess, "run", side_effect=fake_run):
            token_stats.git_sync(message="chore: refresh github stats & prs")

        self.assertEqual(seen_versions, [None])
        self.assertTrue(any(c[:2] == ["git", "commit"] for c in cmds))

    def test_git_sync_skips_commit_when_nothing_changed(self):
        cmds = []

        def fake_run(cmd, **_kw):
            cmds.append(cmd)
            if cmd[:3] == ["git", "status", "--porcelain"]:
                return mock.Mock(returncode=0, stdout="")
            if cmd[:3] == ["git", "rev-list", "--count"]:
                return mock.Mock(returncode=0, stdout="0\n")
            return mock.Mock(returncode=0, stdout="")

        with mock.patch.object(token_stats, "_bump_readme_cache_bust") as mbump, \
             mock.patch.object(token_stats.subprocess, "run", side_effect=fake_run):
            token_stats.git_sync(message="chore: refresh github stats & prs")

        mbump.assert_called_once_with(None)
        self.assertFalse(any(c[:2] == ["git", "commit"] for c in cmds))


if __name__ == "__main__":
    unittest.main()
