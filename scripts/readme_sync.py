#!/usr/bin/env python3
"""Synchronize dynamic Markdown blocks & SEO/GEO data mirrors in README.md and README.zh-CN.md.

Two-writer single-ownership contract:
- Local daemon (token-stats.py / gen_acfufu_card.py) calls sync_daemon_blocks():
  updates ONLY PROFILE_CARD, RECENT_PROJECTS, OSS_SUMMARY, SELECTED_PRS, TOKEN_SECTION
  (never touches WALL).
- GitHub Actions (.github/workflows/wall.yml) calls `readme_sync.py --wall-only`:
  updates ONLY WALL (never touches SVGs, ?v=, or upper/middle README blocks).
"""
import argparse
import html
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
README_EN = ROOT / "README.md"
README_ZH = ROOT / "README.zh-CN.md"

GH_USER = "Acfufu"
RECENT_CACHE = DATA / "recent-repos.json"
SELECTED_PRS_CACHE = DATA / "selected-prs.json"
GH_STATS_FILE = DATA / "gh-stats.json"
TOKEN_SUMMARY_FILE = DATA / "token-summary.json"
WALL_FILE = DATA / "wall.json"
RECENT_TTL = 1800
PR_TTL = 1800
WALL_SHOW = 5

FEATURED_REPOS = frozenset({
    "zcode-prism",
    "lazyzcode",
    "Radar",
    "oncall-agent",
    "readme-showcase",
})

EXCLUDED_REPOS = frozenset({
    "Acfufu",
    "AzurLaneAutoScript",
    "readme-svg-anim-test-20260812",
    "aaa",
    "MyFirstProject",
    "Farrell-Z.github.io",
})

EXCLUDED_PR_REPOS = frozenset({
    "awesome-github-profile-readme",
})

REPO_BLURBS = {
    "repo-governance-kit": {
        "stack": "JavaScript",
        "en": "Zero-dependency cross-repository AI engineering governance toolkit & multi-agent skill bundle.",
        "zh": "零依赖跨仓库 AI 工程治理工具集与多 Agent Skill 套件。",
    },
    "dsh-wiki": {
        "stack": "Python / HTML",
        "en": "DeepWiki-style local repository wiki plugin for DeepSeek Harness — agent-generated with path:line evidence and zero upload.",
        "zh": "面向 DeepSeek Harness 的纯本地仓库 Wiki 插件，由 Agent 生成、附带 path:line 源码引用且零上传。",
    },
    "alas-launcher": {
        "stack": "Rust / Tauri",
        "en": "Self-contained Tauri desktop launcher for AzurLaneAutoScript across macOS (Apple Silicon), Windows, and Linux.",
        "zh": "基于 Tauri 的 AzurLaneAutoScript 跨平台桌面启动器，支持 macOS / Windows / Linux 一键运行。",
    },
    "zcode-repo-wiki": {
        "stack": "Python",
        "en": "Local-only repository wiki generator for ZCode that builds a paged, self-contained HTML site.",
        "zh": "面向 ZCode 的本地仓库 Wiki 生成器，自动构建分页且自包含的离线 HTML 站点。",
    },
    "dsh-desktop": {
        "stack": "JavaScript / Rust",
        "en": "Native macOS Tauri v2 desktop shell wrapping DeepSeek Harness Web GUI with a lightweight Rust bridge.",
        "zh": "基于 Tauri v2 的 DeepSeek Harness macOS 原生桌面壳，以轻量 Rust 管道封装 Web GUI。",
    },
    "reach-guard": {
        "stack": "Python",
        "en": "Strict-mode Python wrapper for Agent-Reach and upstream CLI tools with serial locks, pacing, quotas, and circuit breakers.",
        "zh": "面向 Agent-Reach 及上游 CLI 工具的 Python 防护包装层，提供串行锁、请求节流、配额与熔断机制。",
    },
    "phoenix-cycling-18weapons": {
        "stack": "JavaScript / Canvas",
        "en": "Zero-dependency single-file Canvas arcade game featuring 4 modes, 4 visual styles, and procedural audio.",
        "zh": "零依赖单文件 Canvas 街机小游戏，含 4 模式 × 4 画风与程序化音频。",
    },
    "gull-arcade": {
        "stack": "HTML / Canvas",
        "en": "Three offline HTML5 Canvas mini-games about a seagull on a bicycle.",
        "zh": "三款海鸥骑自行车的离线 HTML5 Canvas 小游戏。",
    },
    "opencode-env": {
        "stack": "Shell",
        "en": "Shell environment helpers for OpenCode setups.",
        "zh": "面向 OpenCode 开发环境的 Shell 配置工具集。",
    },
}

FALLBACK_RECENT_REPOS = [
    {"name": "repo-governance-kit", "url": "https://github.com/Acfufu/repo-governance-kit",
     "lang": "JavaScript", "pushed": "2026-12-08", "desc": REPO_BLURBS["repo-governance-kit"]["en"]},
    {"name": "dsh-wiki", "url": "https://github.com/Acfufu/dsh-wiki", "lang": "HTML",
     "pushed": "2026-11-10", "desc": REPO_BLURBS["dsh-wiki"]["en"]},
    {"name": "alas-launcher", "url": "https://github.com/Acfufu/alas-launcher", "lang": "Rust",
     "pushed": "2026-11-09", "desc": REPO_BLURBS["alas-launcher"]["en"]},
]

PR_BLURBS = {
    "codehubbers/OrbitOS#222": {
        "en": "Theme the auth form colors instead of hard-coding white.",
        "zh": "将登录表单配色接入主题变量，移除硬编码纯白背景。",
    },
    "codehubbers/OrbitOS#224": {
        "en": "Sync the contributing guide with CI workflows and document Refs #.",
        "zh": "同步贡献指南与 CI 检查流程并补充 Refs # 规范说明。",
    },
    "codehubbers/OrbitOS#241": {
        "en": "Announce auth errors for screen readers and convert the password toggle to a button.",
        "zh": "为登录错误提示补充无障碍播报并将密码显隐开关改为语义按钮。",
    },
    "banbanzhige/zeqi#15": {
        "en": "Expand the built-in cross-industry skill taxonomy to 217 entries with English aliases.",
        "zh": "扩充跨行业内置技能词库至 217 条并补齐英文别名。",
    },
    "banbanzhige/zeqi#8": {
        "en": "Fix stale references and verification checklist wording in the contributing guide.",
        "zh": "修正贡献守则中的失效引用与验证清单口径。",
    },
    "xiufengsun/TokenTracker#901": {
        "en": "Add silent launch (menu/tray/panel) and dev-variant isolation.",
        "zh": "新增静默启动（菜单栏/托盘/面板开关）与开发版多实例隔离。",
    },
    "xiufengsun/TokenTracker#934": {
        "en": "Surface Doubao subscription credit windows in the usage limits panel.",
        "zh": "在用量限额面板接入豆包桌面端订阅额度窗口。",
    },
    "xiufengsun/TokenTracker#1014": {
        "en": "Restore ZCode usage history after a provider field rename.",
        "zh": "修复提供方字段更名导致的 ZCode 历史用量遗漏。",
    },
    "mansicer/MaaPilot#43": {
        "en": "Add experimental ZCode harness support and documentation.",
        "zh": "新增实验性 ZCode Harness 支持与接入文档。",
    },
    "mansicer/MaaPilot#42": {
        "en": "Treat all-tasks-completed runs as ok when maa-cli crashes on macOS exit.",
        "zh": "修复 macOS 下 maa-cli 退出崩溃导致已完成任务被误判失败的问题。",
    },
    "Javis603/tokscale#28": {
        "en": "Track WorkBuddy AI usage separately from WorkBuddy.",
        "zh": "将 WorkBuddy AI 与 WorkBuddy 的用量分开统计。",
    },
    "Javis603/token-monitor#1370": {
        "en": "Monitor additional AI provider service status pages.",
        "zh": "扩展 AI 服务商状态页监控覆盖。",
    },
    "openchamber/openchamber#6060": {
        "en": "Restore password field focus after a failed unlock.",
        "zh": "解锁失败后自动恢复密码输入框焦点。",
    },
    "MaaAssistantArknights/MaaMacGui#168": {
        "en": "Add optional launch at login with login-item status and recovery controls.",
        "zh": "新增可选的登录时启动功能，提供登录项状态与恢复操作。",
    },
}

FALLBACK_SELECTED_PRS = [
    {"repo": "codehubbers/OrbitOS", "short": "OrbitOS", "number": 222,
     "url": "https://github.com/codehubbers/OrbitOS/pull/222", "state": "MERGED",
     "title": "fix(auth): theme the auth form colours instead of hard-coding white", "updated": "2026-12-09"},
    {"repo": "banbanzhige/zeqi", "short": "zeqi", "number": 15,
     "url": "https://github.com/banbanzhige/zeqi/pull/15", "state": "MERGED",
     "title": "feat(scoring): 扩充跨行业内置技能词库至 217 条并补齐英文别名（#9）", "updated": "2026-12-09"},
    {"repo": "xiufengsun/TokenTracker", "short": "TokenTracker", "number": 901,
     "url": "https://github.com/xiufengsun/TokenTracker/pull/901", "state": "MERGED",
     "title": "feat: silent start (menu/tray/panel) + dev-variant isolation P0", "updated": "2026-11-29"},
    {"repo": "mansicer/MaaPilot", "short": "MaaPilot", "number": 43,
     "url": "https://github.com/mansicer/MaaPilot/pull/43", "state": "MERGED",
     "title": "Add experimental ZCode harness support and documentation", "updated": "2026-11-25"},
    {"repo": "codehubbers/OrbitOS", "short": "OrbitOS", "number": 241,
     "url": "https://github.com/codehubbers/OrbitOS/pull/241", "state": "OPEN",
     "title": "fix(auth): announce auth errors and make the password toggle a button", "updated": "2026-12-09"},
    {"repo": "Javis603/tokscale", "short": "tokscale", "number": 28,
     "url": "https://github.com/Javis603/tokscale/pull/28", "state": "OPEN",
     "title": "feat(workbuddy-ai): track the WorkBuddy AI edition as its own client", "updated": "2026-12-09"},
]


def fmt_int(n):
    return f"{int(n):,}"


def fmt_tokens(n):
    if n >= 999.5e6:
        return f"{n / 1e9:.1f}B"
    if n >= 999_500:
        return f"{n / 1e6:.1f}M"
    if n >= 999.5:
        return f"{n / 1e3:.0f}K"
    return str(int(n))


def fmt_cost_k(cost):
    return f"{cost / 1000:.1f}K"


def _pct1(p):
    if 0 < p < 0.1:
        return "<0.1%"
    return f"{p:.1f}%".replace(".0%", "%")


def _esc_attr(s):
    return html.escape(s, quote=True)


def _clean_md(s):
    return re.sub(r"\s+", " ", str(s or "")).strip().replace("|", "\\|")


def _gh_token():
    if os.environ.get("GH_TOKEN"):
        return os.environ["GH_TOKEN"]
    try:
        return subprocess.run(
            ["gh", "auth", "token"], capture_output=True, text=True, timeout=8
        ).stdout.strip() or None
    except Exception:
        return None


def _gh_get_json(url):
    """Fetch JSON from GitHub REST API, falling back anonymously on expired local token."""
    tok = _gh_token()
    for use_tok in ([True, False] if tok else [False]):
        hdr = {"User-Agent": "acfufu-readme-sync"}
        if use_tok and tok:
            hdr["Authorization"] = f"Bearer {tok}"
        req = urllib.request.Request(url, headers=hdr)
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 401 and use_tok:
                continue  # expired local token: retry anonymously for public REST endpoint
            raise
    return None


def fetch_recent_repos(limit=3):
    """Fetch public non-fork original repos sorted by pushed_at (works even without auth)."""
    url = f"https://api.github.com/users/{GH_USER}/repos?sort=pushed&per_page=100&type=owner"
    raw = _gh_get_json(url)
    if not isinstance(raw, list):
        return []
    out = []
    for repo in raw:
        name = repo.get("name") or ""
        if (
            repo.get("fork")
            or repo.get("archived")
            or repo.get("private")
            or name in FEATURED_REPOS
            or name in EXCLUDED_REPOS
            or name.startswith("readme-svg-anim-test")
        ):
            continue
        desc = (repo.get("description") or "").strip()
        if not desc and name not in REPO_BLURBS:
            continue
        out.append({
            "name": name,
            "url": repo.get("html_url") or f"https://github.com/{GH_USER}/{name}",
            "lang": repo.get("language") or "Code",
            "pushed": (repo.get("pushed_at") or "")[:10],
            "desc": desc,
        })
        if len(out) >= limit:
            break
    return out


def _pick_diverse_prs(items, limit):
    """Select up to `limit` PRs prioritizing one latest PR per repository before filling."""
    chosen = []
    seen_ids = set()
    seen_repos = set()
    for item in items:
        repo_key = item["repo"].lower()
        item_key = (repo_key, item["number"])
        if repo_key in seen_repos or item_key in seen_ids:
            continue
        chosen.append(item)
        seen_repos.add(repo_key)
        seen_ids.add(item_key)
        if len(chosen) >= limit:
            return chosen
    for item in items:
        item_key = (item["repo"].lower(), item["number"])
        if item_key in seen_ids:
            continue
        chosen.append(item)
        seen_ids.add(item_key)
        if len(chosen) >= limit:
            break
    return chosen


def _normalize_pr_items(raw_items, wanted_state):
    """Filter GitHub search items to valid third-party PRs for `wanted_state`."""
    out = []
    for it in raw_items or []:
        repo_url = it.get("repository_url") or ""
        repo = "/".join(repo_url.rsplit("/", 2)[-2:])
        if not repo or "/" not in repo or repo.startswith(f"{GH_USER}/"):
            continue
        short = repo.split("/", 1)[1]
        if short in EXCLUDED_PR_REPOS or repo in EXCLUDED_PR_REPOS:
            continue
        pr_info = it.get("pull_request") or {}
        merged_at = pr_info.get("merged_at") or ""
        if wanted_state == "MERGED":
            if not merged_at:
                continue
            sort_ts = merged_at
        elif wanted_state == "OPEN":
            if it.get("state") != "open":
                continue
            sort_ts = it.get("updated_at") or it.get("created_at") or ""
        else:
            continue
        num = int(it.get("number") or 0)
        if not num:
            continue
        out.append({
            "repo": repo,
            "short": short,
            "number": num,
            "url": it.get("html_url") or f"https://github.com/{repo}/pull/{num}",
            "state": wanted_state,
            "title": (it.get("title") or "").strip(),
            "updated": sort_ts[:10],
            "_sort": sort_ts,
        })
    out.sort(key=lambda x: (x["_sort"], x["number"]), reverse=True)
    for row in out:
        row.pop("_sort", None)
    return out


def select_prs(merged_raw, open_raw, merged_limit=4, open_limit=2):
    """Build curated automated PR list: recent merged + active open across diverse repos."""
    merged = _normalize_pr_items(merged_raw, "MERGED")
    opened = _normalize_pr_items(open_raw, "OPEN")
    target_total = merged_limit + open_limit
    picked_merged = _pick_diverse_prs(merged, merged_limit)
    picked_open = _pick_diverse_prs(opened, open_limit)
    combined = picked_merged + picked_open
    if len(combined) < target_total:
        used = {(p["repo"].lower(), p["number"]) for p in combined}
        for pool in (merged, opened):
            for item in pool:
                k = (item["repo"].lower(), item["number"])
                if k not in used:
                    combined.append(item)
                    used.add(k)
                if len(combined) >= target_total:
                    break
            if len(combined) >= target_total:
                break
    return combined


def fetch_selected_prs(merged_limit=4, open_limit=2):
    """Fetch recent third-party merged & open PRs from GitHub Search API."""
    merged_res = _gh_get_json(
        f"https://api.github.com/search/issues?q=author:{GH_USER}+type:pr+is:merged&sort=updated&order=desc&per_page=100"
    )
    open_res = _gh_get_json(
        f"https://api.github.com/search/issues?q=author:{GH_USER}+type:pr+is:open&sort=updated&order=desc&per_page=100"
    )
    merged_items = (merged_res or {}).get("items") or []
    open_items = (open_res or {}).get("items") or []
    return select_prs(merged_items, open_items, merged_limit=merged_limit, open_limit=open_limit)


def _load_cached_list(cache_path, ttl, refresh, fetch_fn, fallback, limit, label):
    """Return cached JSON list with TTL refresh, atomic write, and stale/static fallback."""
    if cache_path.exists() and (not refresh or time.time() - cache_path.stat().st_mtime < ttl):
        try:
            cached = json.loads(cache_path.read_text())
            if isinstance(cached, list) and cached:
                return cached[:limit]
        except Exception:
            pass
    if refresh:
        try:
            fresh = fetch_fn()
            if fresh:
                cache_path.parent.mkdir(parents=True, exist_ok=True)
                _atomic_write(cache_path, json.dumps(fresh, ensure_ascii=False, indent=2) + "\n")
                return fresh[:limit]
        except Exception as e:
            print(f"[warn] {label} fetch failed ({e}); falling back", file=sys.stderr)
    if cache_path.exists():
        try:
            cached = json.loads(cache_path.read_text())
            if isinstance(cached, list) and cached:
                return cached[:limit]
        except Exception:
            pass
    return fallback[:limit]


def load_recent_repos(limit=3, refresh=True):
    """Return top recently updated non-featured repos with TTL cache & resilient fallback."""
    return _load_cached_list(
        RECENT_CACHE, RECENT_TTL, refresh,
        lambda: fetch_recent_repos(limit=max(limit, 5)),
        FALLBACK_RECENT_REPOS, limit, "recent repos",
    )


def load_selected_prs(limit=6, refresh=True, merged_limit=4, open_limit=2):
    """Return curated recent third-party PRs with TTL cache & resilient fallback."""
    return _load_cached_list(
        SELECTED_PRS_CACHE, PR_TTL, refresh,
        lambda: fetch_selected_prs(merged_limit=merged_limit, open_limit=open_limit),
        FALLBACK_SELECTED_PRS, limit, "selected PRs",
    )


def _load_json(path):
    try:
        return json.loads(path.read_text())
    except Exception:
        return None


def render_profile_card(gh_stats, version, zh=False):
    st = gh_stats or {}
    langs = ", ".join(f"{n} {p:.1f}%" for n, p in (st.get("langs") or [])[:5])
    tp_names = ", ".join(name.split("/")[-1] for name, _ in (st.get("tp") or [])[:4])
    if zh:
        alt = (
            f"Acfufu GitHub 个人画像卡（含像素宠物 Blossom）：近一年 {fmt_int(st.get('total', 0))} 次贡献、"
            f"{fmt_int(st.get('commits', 0))} 次公开提交与 {fmt_int(st.get('priv', 0))} 次私库提交，"
            f"累计 {fmt_int(st.get('merged_all', 0))} 个合并 PR（含 {fmt_int(st.get('merged_tp', 0))} 个第三方 PR："
            f"{tp_names}）；主力语言 {langs}。"
        )
        dark, light = "assets/profile-zh-dark.svg", "assets/profile-zh-light.svg"
    else:
        alt = (
            f"Acfufu GitHub profile card with Blossom pixel pet: {fmt_int(st.get('total', 0))} contributions, "
            f"{fmt_int(st.get('commits', 0))} public and {fmt_int(st.get('priv', 0))} private commits, "
            f"{fmt_int(st.get('merged_all', 0))} merged PRs ({fmt_int(st.get('merged_tp', 0))} in third-party repos: "
            f"{tp_names}); top languages {langs}."
        )
        dark, light = "assets/profile-dark.svg", "assets/profile-light.svg"
    q = f"?v={version}" if version else ""
    return (
        "<picture>\n"
        f'  <source media="(prefers-color-scheme: dark)" srcset="{dark}{q}">\n'
        f'  <source media="(prefers-color-scheme: light)" srcset="{light}{q}">\n'
        f'  <img src="{dark}{q}" width="100%" alt="{_esc_attr(alt)}">\n'
        "</picture>"
    )


def render_recent_projects(repos, zh=False):
    lines = []
    for r in repos:
        name = r["name"]
        url = r["url"]
        blurb = REPO_BLURBS.get(name) or {}
        stack = blurb.get("stack") or r.get("lang") or "Code"
        desc = blurb.get("zh" if zh else "en") or _clean_md(r.get("desc", ""))
        if len(desc) > 150:
            desc = desc[:147].rstrip() + "..."
        pushed = r.get("pushed") or ""
        if zh:
            date_part = f" · *更新于 {pushed}*" if pushed else ""
            lines.append(f"- **[{name}]({url})** · `{stack}`{date_part} — {desc}")
        else:
            date_part = f" · *updated {pushed}*" if pushed else ""
            lines.append(f"- **[{name}]({url})** · `{stack}`{date_part} — {desc}")
    return "\n".join(lines)


def render_oss_summary(gh_stats, zh=False):
    st = gh_stats or {}
    merged_all = fmt_int(st.get("merged_all", 0))
    merged_tp = fmt_int(st.get("merged_tp", 0))
    tp_list = st.get("tp") or []
    upstream = fmt_int(st.get("upstream", 0))
    repo_links = []
    for full, info in tp_list[:4]:
        short = full.split("/")[-1]
        prs = info.get("prs", 0)
        if zh:
            repo_links.append(f"[{short}](https://github.com/{full})（{prs} PR）")
        else:
            unit = "PR" if prs == 1 else "PRs"
            repo_links.append(f"[{short}](https://github.com/{full}) ({prs} {unit})")
    if zh:
        repos_txt = "、".join(repo_links)
        return (
            f"累计 **{merged_all} 个合并 PR**（向 **{len(tp_list)}** 个第三方仓库合并 **{merged_tp} 个 PR**、"
            f"贡献 **{upstream} 次上游补丁提交**），主力贡献包括 {repos_txt}。"
        )
    if len(repo_links) > 2:
        repos_txt = ", ".join(repo_links[:-1]) + ", and " + repo_links[-1]
    elif len(repo_links) == 2:
        repos_txt = f"{repo_links[0]} and {repo_links[1]}"
    else:
        repos_txt = "".join(repo_links)
    return (
        f"**{merged_all} merged PRs** overall (**{merged_tp}** across **{len(tp_list)}** third-party repos "
        f"+ **{upstream}** upstream patch commits), led by {repos_txt}."
    )


def render_selected_prs(prs, zh=False):
    state_zh = {"MERGED": "已合并", "OPEN": "开放中", "CLOSED": "已关闭"}
    lines = []
    for pr in prs or []:
        repo = pr["repo"]
        short = pr.get("short") or repo.split("/")[-1]
        num = pr["number"]
        url = pr["url"]
        state = (pr.get("state") or "OPEN").upper()
        badge = state_zh.get(state, state) if zh else state
        blurb = PR_BLURBS.get(f"{repo}#{num}") or {}
        desc = blurb.get("zh" if zh else "en") or _clean_md(pr.get("title", ""))
        if len(desc) > 140:
            desc = desc[:137].rstrip() + "..."
        lines.append(f"- **[{short} #{num}]({url})** · `{badge}` — {desc}")
    return "\n".join(lines)


def render_token_section(summary, gh_stats, version, zh=False):
    ts = summary or {}
    gh = gh_stats or {}
    total_tok = ts.get("total_tokens", 0)
    total_str = fmt_tokens(total_tok)
    cost_str = fmt_cost_k(ts.get("total_cost", 0.0))
    calls = ts.get("calls", 0)
    calls_plus = f"{calls / 1000:.0f}K+" if calls >= 1000 else str(calls)
    updated = ts.get("updated") or ""
    period_start = ts.get("period_start") or "2026-03"
    top_tools = ts.get("top_tools") or []
    top_models = ts.get("top_models") or []
    stats = ts.get("stats") or {}
    inp = stats.get("input", 0)
    out = stats.get("output", 0)
    cached = stats.get("cached", 0)
    cc = stats.get("cc", 0)
    denom = inp + out + cached + cc
    cpct = cached / denom * 100 if denom else 0.0
    peak_day = ts.get("peak_day") or ""
    peak_tok = fmt_tokens(ts.get("peak_day_tokens", 0))
    today_tok = fmt_tokens(ts.get("today_tokens", 0))

    tools_inline = (", " if not zh else "、").join(
        f"**{name}** ({_pct1(pct)})" for name, _, pct in top_tools[:5]
    )
    tools_plain = ", ".join(f"{name} {_pct1(pct)}" for name, _, pct in top_tools[:5])
    models_plain = ", ".join(f"{name} {_pct1(pct)}" for name, _, pct in top_models[:5])

    q = f"?v={version}" if version else ""
    if zh:
        summary_line = (
            f"累计 **{total_str} tokens** · 估算成本 **\\${cost_str}** · **{calls_plus} 次调用**"
            f"（自 {period_start} 起）· 主力工具：{tools_inline} · 更新于 {updated}"
        )
        alt = (
            f"Acfufu AI Token 用量看板：累计 {total_str} tokens、估算成本 ${cost_str}、{calls_plus} 次调用，"
            f"缓存命中 {cpct:.0f}%，单日峰值 {peak_day} ({peak_tok})；"
            f"主要工具 {tools_plain}；高频模型 {models_plain}（更新于 {updated}）。"
        )
        dark, light = "token-stats-zh-dark.svg", "token-stats-zh-light.svg"
        mirror_summary = "结构化指标明细（纯文本数据镜像，便于检索与无障碍阅读）"
    else:
        summary_line = (
            f"**{total_str} tokens** · **\\${cost_str}** est. cost · **{calls_plus} calls** "
            f"(since {period_start}) · Top tools: {tools_inline} · Updated {updated}"
        )
        alt = (
            f"Acfufu AI token usage dashboard: {total_str} tokens, ${cost_str} estimated cost, "
            f"{calls_plus} calls, {cpct:.0f}% cached, peak day {peak_day} ({peak_tok}); "
            f"top tools {tools_plain}; top models {models_plain} (updated {updated})."
        )
        dark, light = "token-stats-dark.svg", "token-stats-light.svg"
        mirror_summary = "Structured metrics (plain-text data mirror for search & accessibility)"

    picture = (
        "<picture>\n"
        f'  <source media="(prefers-color-scheme: dark)" srcset="{dark}{q}">\n'
        f'  <source media="(prefers-color-scheme: light)" srcset="{light}{q}">\n'
        f'  <img src="{dark}{q}" width="100%" alt="{_esc_attr(alt)}">\n'
        "</picture>"
    )

    def _fmt_share(p):
        if 0 < p < 0.1:
            return f"{p:.2f}%"
        return f"{p:.1f}%"

    # Layer 3: Collapsible structured plain-text data mirror (GitHub + AI Token Telemetry)
    langs_str = ", ".join(f"{n} {p:.1f}%" for n, p in (gh.get("langs") or []))
    tp_parts = []
    for name, v in (gh.get("tp") or []):
        prs = v.get("prs", 0)
        patches = v.get("patches", 0)
        if zh:
            tp_parts.append(f"{name}（{prs} PR / {patches} 补丁提交）")
        else:
            p_unit = "patch" if patches == 1 else "patches"
            tp_parts.append(f"{name} ({prs} PR / {patches} {p_unit})")
    tp_str = ("、".join(tp_parts)) if zh else (", ".join(tp_parts))
    tools_rows = "\n".join(
        f"| {name} | {fmt_tokens(tok)} | {_fmt_share(pct)} |" for name, tok, pct in top_tools
    )
    models_rows = "\n".join(
        f"| {name} | {fmt_tokens(tok)} | {_fmt_share(pct)} |" for name, tok, pct in top_models[:10]
    )

    if zh:
        mirror = (
            f"<details>\n<summary>{mirror_summary}</summary>\n\n"
            "#### GitHub 活跃与开源统计\n\n"
            "| 指标 | 数值 |\n| :--- | :--- |\n"
            f"| 近一年总贡献 | {fmt_int(gh.get('total', 0))} |\n"
            f"| 公开提交 / 私库提交 | {fmt_int(gh.get('commits', 0))} / +{fmt_int(gh.get('priv', 0))} |\n"
            f"| 累计合并 PR（近 30 天） | {fmt_int(gh.get('merged_all', 0))}（{fmt_int(gh.get('merged_30', 0))}） |\n"
            f"| 第三方合并 PR / 上游补丁提交 | {fmt_int(gh.get('merged_tp', 0))} / {fmt_int(gh.get('upstream', 0))} |\n"
            f"| 关注者 / 公开原创仓库 | {fmt_int(gh.get('followers', 0))} / {fmt_int(gh.get('repos', 0))} |\n"
            f"| 公开提交语言分布 | {langs_str} |\n"
            f"| 第三方贡献仓库 | {tp_str} |\n\n"
            "#### AI Token 用量总览（数据源：Magpie 总账）\n\n"
            "| 指标 | 数值 |\n| :--- | :--- |\n"
            f"| 累计 Token / 估算成本 | {total_str} / \\${cost_str} |\n"
            f"| 调用次数 / 统计起始 | {fmt_int(calls)} / {period_start} |\n"
            f"| 输入 / 输出 / 缓存读 / 缓存写 | {fmt_tokens(inp)} / {fmt_tokens(out)} / {fmt_tokens(cached)}（{cpct:.1f}%） / {fmt_tokens(cc)} |\n"
            f"| 单日峰值 / 今日用量 | {peak_day}（{peak_tok}） / {today_tok} |\n"
            f"| 工具总数 / 模型总数 | {ts.get('n_tools', len(top_tools))} / {ts.get('n_models', len(top_models))} |\n"
            f"| 最近同步日期 | {updated} |\n\n"
            "#### 按工具分布\n\n"
            "| 工具 | 用量 | 占比 |\n| :--- | :--- | :--- |\n"
            f"{tools_rows}\n\n"
            "#### 高频模型 Top 10\n\n"
            "| 模型 | 用量 | 占比 |\n| :--- | :--- | :--- |\n"
            f"{models_rows}\n\n"
            "</details>"
        )
    else:
        mirror = (
            f"<details>\n<summary>{mirror_summary}</summary>\n\n"
            "#### GitHub Activity & Open-Source Metrics\n\n"
            "| Metric | Value |\n| :--- | :--- |\n"
            f"| Total Contributions (last year) | {fmt_int(gh.get('total', 0))} |\n"
            f"| Public / Private Commits | {fmt_int(gh.get('commits', 0))} / +{fmt_int(gh.get('priv', 0))} |\n"
            f"| Merged Pull Requests (last 30d) | {fmt_int(gh.get('merged_all', 0))} ({fmt_int(gh.get('merged_30', 0))}) |\n"
            f"| Third-Party Merged PRs / Upstream Patches | {fmt_int(gh.get('merged_tp', 0))} / {fmt_int(gh.get('upstream', 0))} |\n"
            f"| Followers / Owned Repositories | {fmt_int(gh.get('followers', 0))} / {fmt_int(gh.get('repos', 0))} |\n"
            f"| Primary Languages (commit-weighted, public) | {langs_str} |\n"
            f"| Third-Party Repositories | {tp_str} |\n\n"
            "#### AI Token Usage Overview (Source: Magpie Ledger)\n\n"
            "| Metric | Value |\n| :--- | :--- |\n"
            f"| Total Tokens / Estimated Cost | {total_str} / \\${cost_str} |\n"
            f"| Total Calls / Since | {fmt_int(calls)} / {period_start} |\n"
            f"| Input / Output / Cached / Cache Write | {fmt_tokens(inp)} / {fmt_tokens(out)} / {fmt_tokens(cached)} ({cpct:.1f}%) / {fmt_tokens(cc)} |\n"
            f"| Peak Day / Today | {peak_day} ({peak_tok}) / {today_tok} |\n"
            f"| Active Tools / Models | {ts.get('n_tools', len(top_tools))} / {ts.get('n_models', len(top_models))} |\n"
            f"| Last Updated | {updated} |\n\n"
            "#### Usage by AI Coding Tool\n\n"
            "| Tool | Tokens | Share |\n| :--- | :--- | :--- |\n"
            f"{tools_rows}\n\n"
            "#### Top Models\n\n"
            "| Model | Tokens | Share |\n| :--- | :--- | :--- |\n"
            f"{models_rows}\n\n"
            "</details>"
        )

    return f"{summary_line}\n\n{picture}\n\n{mirror}"


def load_wall_entries():
    raw = _load_json(WALL_FILE)
    if not isinstance(raw, list):
        return [("Acfufu", "wall initialized", "Sep 7")]
    rows = []
    for e in raw:
        if isinstance(e, dict) and all(isinstance(e.get(k), str) and e[k] for k in ("user", "msg", "date")):
            rows.append((e["user"], e["msg"], e["date"]))
    return rows or [("Acfufu", "wall initialized", "Sep 7")]


def render_wall(entries, zh=False):
    shown = list(reversed(entries[-WALL_SHOW:]))  # newest first for immediate readability
    lines = []
    for user, msg, date in shown:
        u = _clean_md(user)
        m = _clean_md(msg)
        d = _clean_md(date)
        if zh:
            lines.append(f"- **[@{u}](https://github.com/{u})**：{m} *（{d}）*")
        else:
            lines.append(f"- **[@{u}](https://github.com/{u})**: {m} *({d})*")
    return "\n".join(lines)


def replace_block(text, name, content):
    pat = re.compile(
        rf"(<!-- {re.escape(name)}:START -->)\n.*?(<!-- {re.escape(name)}:END -->)",
        re.S,
    )
    if not pat.search(text):
        raise ValueError(f"missing marker block <!-- {name}:START --> ... <!-- {name}:END -->")
    return pat.sub(lambda m: f"{m.group(1)}\n{content}\n{m.group(2)}", text, count=1)


def _atomic_write(path, content):
    tmp = path.with_suffix(path.suffix + f".{os.getpid()}.tmp")
    tmp.write_text(content, encoding="utf-8")
    os.replace(tmp, path)


def _extract_existing_version(text):
    m = re.search(r"\?v=(\d+)", text)
    return m.group(1) if m else str(int(time.time()))


def sync_daemon_blocks(version=None, refresh_recent=True, refresh_prs=None,
                       token_summary=None, gh_stats=None, selected_prs=None):
    """Update daemon-owned README blocks only (never touches WALL)."""
    if refresh_prs is None:
        refresh_prs = refresh_recent
    gh = gh_stats or _load_json(GH_STATS_FILE) or {}
    ts = token_summary or _load_json(TOKEN_SUMMARY_FILE) or {}
    recent = load_recent_repos(limit=3, refresh=refresh_recent)
    prs = selected_prs if selected_prs is not None else load_selected_prs(limit=6, refresh=refresh_prs)

    for path, zh in ((README_EN, False), (README_ZH, True)):
        if not path.exists():
            continue
        orig = path.read_text(encoding="utf-8")
        text = orig
        ver = str(version) if version is not None else _extract_existing_version(text)
        text = replace_block(text, "PROFILE_CARD", render_profile_card(gh, ver, zh=zh))
        text = replace_block(text, "RECENT_PROJECTS", render_recent_projects(recent, zh=zh))
        text = replace_block(text, "OSS_SUMMARY", render_oss_summary(gh, zh=zh))
        text = replace_block(text, "SELECTED_PRS", render_selected_prs(prs, zh=zh))
        if ts:
            text = replace_block(text, "TOKEN_SECTION", render_token_section(ts, gh, ver, zh=zh))
        if text != orig:
            _atomic_write(path, text)


def sync_wall_only():
    """Update ONLY the WALL block in both READMEs (used by .github/workflows/wall.yml)."""
    entries = load_wall_entries()
    for path, zh in ((README_EN, False), (README_ZH, True)):
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        text = replace_block(text, "WALL", render_wall(entries, zh=zh))
        _atomic_write(path, text)


def main():
    ap = argparse.ArgumentParser(description="Sync dynamic README blocks & GEO data mirrors.")
    ap.add_argument("--wall-only", action="store_true",
                    help="Update only <!-- WALL --> blocks from data/wall.json (for wall.yml CI)")
    ap.add_argument("--version", type=str, default=None,
                    help="Cache-bust ?v= version for SVG images")
    ap.add_argument("--no-fetch", action="store_true",
                    help="Use cached data/recent-repos.json without hitting GitHub API")
    args = ap.parse_args()
    if args.wall_only:
        sync_wall_only()
        print("synced WALL blocks in README.md and README.zh-CN.md")
    else:
        sync_daemon_blocks(version=args.version, refresh_recent=not args.no_fetch)
        print("synced daemon blocks in README.md and README.zh-CN.md")


if __name__ == "__main__":
    main()
