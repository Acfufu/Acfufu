#!/usr/bin/env python3
"""Generate assets/profile{,-zh}-{dark,light}.svg — Acfufu's unified profile card.

Single-window compact terminal card (960x388, ~31% shorter than the retired
two-window 564px layout):
- Top band: Blossom HD pixel pet (base64 PNG frames from blossom_hd_frames.py;
  shared SMIL macro-loop + Asia/Shanghai slot baking + mood tier from
  data/mood.json; night holds idle blink frame = asleep) alongside high-signal
  identity, stack, ML/DL engineering roots, and live pet mood (internal atlas /
  frame / path debug telemetry retired).
- Bottom band: Compact GitHub statistics in the token dashboard's bar dialect —
  4 core metrics + private/30d footnote on the left; top-3 third-party repo
  contribution bars (with fold footnote and dedicated value column) and a
  commit-weighted primary-language stacked bar + dot legend on the right.

Numbers are real public GitHub data baked at generation time (one GraphQL +
paginated Search calls, cached to data/gh-stats.json with a 2h TTL; on failure a
cached or built-in FALLBACK_STATS snapshot keeps the card alive). Private
contributions surface only as the aggregate "+N private commits" footnote.

The standalone wall SVG (assets/wall-*.svg) is retired: Guestbook is now an
interactive Markdown block in README maintained by .github/workflows/wall.yml.
Glossary: CONTEXT.md.
"""
import getpass
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from card_motion import animate_card  # noqa: E402
from blossom_hd_frames import BOX, STATES  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
# per-user cache：共享 /tmp 固定名会被其他本地账户投毒——字体 b64 会被整文件
# 内嵌进公开 SVG（等于本地任意文件读外泄原语），图标 path 则可被注入涂改
CACHE = Path(tempfile.gettempdir()) / f"dahan-replica-cache-{getpass.getuser()}"
REPO_CACHE = ROOT / "assets" / "gen-cache"  # vendored copy so CI never needs the network

W = 960
H = 388  # unified single-window card: top pet+identity band + bottom gh stats band
CARD_X, CARD_W, R = 4, 952, 12
TB_H = 38
BAND_DIV_Y = 194
STATS_TOP = 214
LG_BOTTOM = 372
RX, PAD2, RIGHT = 474, 20, 940
TP_MAX, TP_STEP = 3, 20

DARK = {
    "card": "#0a0e14", "titlebar": "#111826", "border": "#22406a",
    "title": "#e6edf3", "user": "#58a6ff", "desc": "#c9d1d9",
    "ok": "#a5d6ff", "liv": "#f0d861", "green": "#3fa060",
    # token-dashboard dialect shades (token-stats.py PAL)
    "muted": "#7d8fa6", "faint": "#687688", "track": "#161b22",
}
LIGHT = dict(
    DARK,
    card="#ffffff", titlebar="#f6f8fa", border="#a9c4e4",
    title="#1f2328", user="#0969da", desc="#424a53",
    ok="#0a5cc2", liv="#9a6700", green="#1a7f37",
    muted="#657385", faint="#768390", track="#ebedf0",
)

MONO = ("'Plex',ui-monospace,'SF Mono',Menlo,Consolas,'PingFang SC',"
        "'Hiragino Sans GB','Microsoft YaHei',monospace")

# Nerd Font glyphs baked to paths (PUA code points can't ride on viewer fonts
# inside SVG-as-<img>). Codicon CC-BY-4.0; octicons MIT; JetBrains Mono NF OFL.
NF_FILE = REPO_CACHE / "nerdfont_glyphs.json"
NF = json.loads(NF_FILE.read_text())
NF_S = 13.5 / NF["upem"]

REPO_PAL = ["#58a6ff", "#f0883e", "#3fb950", "#bc8cff", "#f85149", "#39c5cf", "#db61a2"]
LINGUIST = {
    "JavaScript": "#f1e05a", "Python": "#3572A5", "Swift": "#F05138",
    "Rust": "#dea584", "Go": "#00ADD8", "Shell": "#89e051",
    "TypeScript": "#3178c6", "C#": "#178600", "C++": "#f34b7d",
}

GH_USER = "Acfufu"
GH_STATS_CACHE = ROOT / "data" / "gh-stats.json"
GH_TTL = 2 * 3600

FALLBACK_STATS = {
    "followers": 88, "repos": 50, "stars": 7,
    "commits": 2649, "priv": 2364, "total": 5236,
    "merged_all": 69, "merged_30": 11, "issues_all": 54,
    "upstream": 75, "contributed": 6, "merged_tp": 50,
    "tp": [
        ("xiufengsun/TokenTracker", {"prs": 42, "patches": 55}),
        ("codehubbers/OrbitOS", {"prs": 2, "patches": 11}),
        ("mansicer/MaaPilot", {"prs": 2, "patches": 4}),
        ("banbanzhige/zeqi", {"prs": 2, "patches": 4}),
        ("Javis603/token-monitor", {"prs": 1, "patches": 1}),
        ("openchamber/openchamber", {"prs": 1, "patches": 0}),
    ],
    "langs": [
        ("JavaScript", 54.8131), ("Python", 28.3881), ("Swift", 6.1155),
        ("Rust", 5.4738), ("Go", 4.4923), ("Other", 0.7173),
    ],
}

CST = timezone(timedelta(hours=8))
SLEEP_MS = [600, 150, 150, 4000, 150, 800]  # night: idle's blink frame held = asleep
MOOD_FILE = ROOT / "data" / "mood.json"
TIERS = ("hot", "calm", "quiet")

BEAT = {
    "morning": {
        "hot":   [("idle", 1), ("waving", 1), ("idle", 2), ("waving", 1),
                  ("idle", 3), ("waving", 1), ("idle", 3)],
        "calm":  [("idle", 2), ("waving", 1), ("idle", 2), ("waving", 1),
                  ("idle", 3), ("waving", 1), ("idle", 4)],
        "quiet": [("idle", 3), ("waving", 1), ("idle", 4), ("waving", 1), ("idle", 5)],
    },
    "day": {
        "hot":   [("idle", 2), ("waving", 1), ("idle", 2), ("waiting", 1),
                  ("idle", 2), ("waving", 1), ("idle", 3), ("waiting", 1), ("idle", 3)],
        "calm":  [("idle", 3), ("waving", 1), ("idle", 3), ("waiting", 1),
                  ("idle", 4), ("waving", 1), ("idle", 5)],
        "quiet": [("idle", 5), ("waving", 1), ("idle", 5), ("waiting", 1), ("idle", 6)],
    },
    "evening": {
        "hot":   [("idle", 2), ("waiting", 1), ("idle", 2), ("waving", 1),
                  ("idle", 3), ("waiting", 1), ("idle", 3), ("waving", 1), ("idle", 3)],
        "calm":  [("idle", 3), ("waiting", 1), ("idle", 3), ("waiting", 1),
                  ("idle", 4), ("waving", 1), ("idle", 4)],
        "quiet": [("idle", 4), ("waiting", 1), ("idle", 4), ("waving", 1),
                  ("idle", 4), ("failed", 1), ("idle", 4)],
    },
}

SLOT_ZH = {"morning": "清晨", "day": "白昼", "evening": "傍晚", "night": "深夜"}

MOOD = {
    ("morning", "hot"):   ("playful · chirpy good-mornings", "元气满满道早安"),
    ("morning", "calm"):  ("calm · morning greetings among the blossoms", "在花间道早安"),
    ("morning", "quiet"): ("sleepy · a slow sleepy hello", "懒洋洋地说早安"),
    ("day", "hot"):       ("playful · frolicking in the flower field", "在花田里撒欢"),
    ("day", "calm"):      ("calm · tending the blossoms", "在花田里巡逻"),
    ("day", "quiet"):     ("sleepy · dozing among the blossoms", "在花间打盹"),
    ("evening", "hot"):   ("lively · chasing the last sunbeams", "追着晚霞跑"),
    ("evening", "calm"):  ("calm · waiting for the stars", "在花间等星星"),
    ("evening", "quiet"): ("wistful · stargazing (mind the step)", "等星星时摔了一跤"),
    ("night", "hot"):     ("asleep · napping under the flowers (shh)", "在花下睡着（嘘）"),
    ("night", "calm"):    ("asleep · napping under the flowers (shh)", "在花下睡着（嘘）"),
    ("night", "quiet"):   ("asleep · napping under the flowers (shh)", "在花下睡着（嘘）"),
}


def current_slot():
    h = datetime.now(CST).hour
    if 6 <= h < 9:
        return "morning"
    if 9 <= h < 18:
        return "day"
    if 18 <= h < 22:
        return "evening"
    return "night"


def load_tier():
    """当日强度档（hot/calm/quiet），读 token-stats 守护写的 data/mood.json。
    缺失 / 非当日 / 坏行一律回退 calm：外部数据只降级观感，不弄坏卡片。"""
    try:
        d = json.loads(MOOD_FILE.read_text())
    except Exception:
        return "calm"
    today = datetime.now(CST).date().isoformat()
    if isinstance(d, dict) and d.get("date") == today and d.get("tier") in TIERS:
        return d["tier"]
    return "calm"


STR = {
    "en": dict(
        aria="Acfufu GitHub profile card",
        tb_cap="AI Engineer · Full-Stack",
        who_title="Acfufu · AI Coding & Harness Agent Tooling",
        stack_val="JS · Python · Swift · Rust · Go · ZCode / Codex / OpenCode / Claude",
        roots_val="ML/DL · 3D Vision (MVSNet) · RecSys · Multimodal LLM · Hybrid RAG",
        pet_prefix="blossom · ",
        id_meta="@acfufu · @codefufuai · {followers} followers · {repos} repos · {slot} {baked}",
        gh_label="GITHUB ACTIVITY",
        stats_rows=[
            ("history", "Total Contributions (1y)", "total"),
            ("commit", "Public Commits (1y)", "commits"),
            ("prs", "Merged Pull Requests", "merged_all"),
            ("feather", "Upstream Patch Commits", "upstream"),
        ],
        priv_foot="+{priv} private commits · {merged_30} PRs merged (30d)",
        tp_label="THIRD-PARTY · {n} MERGED",
        cap_tp="{tot} total · {m} repos",
        tp_foot="faded = patch commits · {detail}",
        tp_foot_short="faded = patches · {detail}",
        tp_foot_more="+{k} more",
        tp_foot_fold="faded = patch commits · +{k} more repo · {m} merged",
        tp_foot_fold_pl="faded = patch commits · +{k} more repos · {m} merged",
        lg_label="LANGUAGES · BY COMMITS",
        cap_lg="{commits} public commits",
        lg_more="+{k} langs",
    ),
    "zh": dict(
        aria="Acfufu GitHub 个人画像卡",
        tb_cap="AI 工程 · 全栈开发",
        who_title="Acfufu · AI Coding / Harness Agent 工具链构建者",
        stack_val="JS · Python · Swift · Rust · Go · ZCode / Codex / OpenCode / Claude",
        roots_val="ML/DL · 3D 视觉 (MVSNet) · 推荐系统 · 多模态大模型微调 · RAG",
        pet_prefix="blossom · ",
        id_meta="@acfufu · @codefufuai · {followers} 关注者 · {repos} 仓库 · {slot} {baked}",
        gh_label="GITHUB 活跃统计",
        stats_rows=[
            ("history", "总贡献（近一年）", "total"),
            ("commit", "公开提交（近一年）", "commits"),
            ("prs", "累计合并 PR", "merged_all"),
            ("feather", "上游补丁提交", "upstream"),
        ],
        priv_foot="另有 {priv} 次私库提交 · 近 30 天合并 {merged_30} PR",
        tp_label="三方贡献 · {n} 合并",
        cap_tp="合计 {tot} · {m} 个仓库",
        tp_foot="淡段 = 补丁提交 · {detail}",
        tp_foot_short="淡段 = 补丁 · {detail}",
        tp_foot_more="另 {k} 仓",
        tp_foot_fold="淡段 = 补丁提交 · 另折叠 {k} 仓 · {m} 次合并",
        tp_foot_fold_pl="淡段 = 补丁提交 · 另折叠 {k} 仓 · {m} 次合并",
        lg_label="提交语言占比",
        cap_lg="{commits} 次公开提交",
        lg_more="其余 {k} 种",
    ),
}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def fmt(n):
    return f"{n:,}"


def _gh_token():
    """Actions 注入 GH_TOKEN；本地 daemon 走 gh cli 的凭据。都拿不到返回
    None —— load_gh_stats 据此直接走兜底快照，不打无凭据的 API。"""
    if os.environ.get("GH_TOKEN"):
        return os.environ["GH_TOKEN"]
    try:
        return subprocess.run(["gh", "auth", "token"], capture_output=True,
                              text=True, timeout=10).stdout.strip() or None
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None


def _gh_api(path=None, query=None):
    tok = _gh_token()
    hdr = {"User-Agent": "card-builder"}
    if tok:
        hdr["Authorization"] = f"Bearer {tok}"
    if query:  # graphql POST
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=json.dumps({"query": query}).encode(),
            headers=dict(hdr, **{"Content-Type": "application/json"}),
        )
    else:  # REST GET
        req = urllib.request.Request(f"https://api.github.com/{path}", headers=hdr)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read())


def _fetch_all_merged_pr_urls():
    """Paginate author merged PR search so third-party counts never truncate at 100."""
    urls = []
    for page in range(1, 11):  # GitHub Search API returns at most 1,000 results
        res = _gh_api(
            f"search/issues?q=author:{GH_USER}+type:pr+is:merged&per_page=100&page={page}"
        )
        items = res.get("items") or []
        urls.extend(it["repository_url"] for it in items)
        if len(items) < 100 or len(urls) >= int(res.get("total_count") or 0):
            break
    return urls


def fetch_gh_stats():
    """Real GitHub numbers, public scope: one graphql + paginated search calls."""
    q = (
        "query { user(login: \"%s\") { followers { totalCount } "
        "repositories(first: 100, ownerAffiliations: OWNER, isFork: false) { "
        "totalCount nodes { stargazerCount } } "
        "contributionsCollection { totalCommitContributions restrictedContributionsCount "
        "contributionCalendar { totalContributions } "
        "commitContributionsByRepository(maxRepositories: 100) { contributions { totalCount } "
        "repository { nameWithOwner owner { login } primaryLanguage { name } } } } } "
        "}" % GH_USER)
    assert q.count("{") == q.count("}"), "graphql brace imbalance"
    u = _gh_api(query=q)["data"]["user"]
    since = (datetime.now(timezone.utc) - timedelta(days=30)).strftime("%Y-%m-%d")
    merged = _gh_api("search/issues?q=author:%s+type:pr+is:merged&per_page=1" % GH_USER)
    merged30 = _gh_api("search/issues?q=author:%s+type:pr+is:merged+merged:%%3E=%s&per_page=1"
                       % (GH_USER, since))
    issues = _gh_api("search/issues?q=author:%s+type:issue&per_page=1" % GH_USER)
    return {
        "followers": u["followers"]["totalCount"],
        "repos": u["repositories"]["totalCount"],
        "stars": sum(n["stargazerCount"] for n in u["repositories"]["nodes"]),
        "commits": u["contributionsCollection"]["totalCommitContributions"],
        "priv": u["contributionsCollection"]["restrictedContributionsCount"],
        "total": u["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        "byrepo": [
            (
                r["repository"]["nameWithOwner"],
                r["repository"]["owner"]["login"],
                r["repository"]["primaryLanguage"]["name"] if r["repository"]["primaryLanguage"] else None,
                r["contributions"]["totalCount"],
            )
            for r in u["contributionsCollection"]["commitContributionsByRepository"]
        ],
        "merged_all": merged["total_count"],
        "merged_30": merged30["total_count"],
        "issues_all": issues["total_count"],
        "merged_pr_urls": _fetch_all_merged_pr_urls(),
    }


def normalize_gh_stats(raw):
    """Raw payload → card numbers: third-party union, commit-weighted languages."""
    lang_w = {}
    tp_commits = {}
    upstream = 0
    for name, owner, lang, n in raw["byrepo"]:
        if owner != GH_USER:
            upstream += n
            tp_commits[name] = tp_commits.get(name, 0) + n
        if lang and n:
            lang_w[lang] = lang_w.get(lang, 0) + n
    merged_by_repo = {}
    for url in raw["merged_pr_urls"]:
        name = "/".join(url.rsplit("/", 2)[-2:])
        if not name.startswith(f"{GH_USER}/"):
            merged_by_repo[name] = merged_by_repo.get(name, 0) + 1
    tp = {
        name: {"prs": merged_by_repo.get(name, 0), "patches": tp_commits.get(name, 0)}
        for name in set(tp_commits) | set(merged_by_repo)
    }
    tot = sum(lang_w.values()) or 1
    langs = sorted(lang_w.items(), key=lambda kv: (-kv[1], kv[0].lower()))
    if len(langs) > 5:
        rest = sum(v for _, v in langs[5:])
        langs = langs[:5] + [("Other", rest)]
    return {
        "followers": raw["followers"], "repos": raw["repos"], "stars": raw["stars"],
        "commits": raw["commits"], "priv": raw["priv"], "total": raw["total"],
        "merged_all": raw["merged_all"], "merged_30": raw["merged_30"],
        "issues_all": raw["issues_all"],
        "upstream": upstream, "contributed": len(tp),
        "merged_tp": sum(v["prs"] for v in tp.values()),
        "tp": sorted(tp.items(), key=lambda kv: (-(kv[1]["prs"] + kv[1]["patches"]), -kv[1]["prs"], kv[0].lower())),
        "langs": [(name, v / tot * 100) for name, v in langs],
    }


def _read_cached_stats(cache=GH_STATS_CACHE):
    if not cache.exists():
        return None
    try:
        return json.loads(cache.read_text())
    except Exception as e:
        print(f"[warn] {cache}: {e}", file=sys.stderr)
        return None


def _canonical_json(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True)


def load_gh_stats(force=False):
    """新鲜缓存 → 直读；过期或 force → 重取并写回；取数失败 → 旧缓存兜底；
    连缓存都没有 → 内置快照。外部数据只降级新鲜度，不弄坏卡片。"""
    cache = GH_STATS_CACHE
    cached = _read_cached_stats(cache)
    if not force and cached is not None and time.time() - cache.stat().st_mtime < GH_TTL:
        return cached
    try:
        st = normalize_gh_stats(fetch_gh_stats())
        cache.parent.mkdir(parents=True, exist_ok=True)
        tmp = cache.with_suffix(cache.suffix + f".{os.getpid()}.tmp")
        tmp.write_text(json.dumps(st, ensure_ascii=False))
        os.replace(tmp, cache)
        return st
    except Exception as e:
        print(f"[warn] gh stats fetch failed ({e}); falling back", file=sys.stderr)
    if cached is not None:
        return cached
    return FALLBACK_STATS


def font_face_css():
    parts = []
    for weight, name in (("normal", "reg"), ("bold", "bold")):
        b64 = None
        for base in (CACHE, REPO_CACHE):
            p = base / f"plex-{name}.b64"
            if p.exists():
                b64 = p.read_text().strip()
                break
        if b64:
            parts.append(
                f"@font-face{{font-family:'Plex';font-style:normal;font-weight:{weight};"
                f"src:url(data:font/truetype;base64,{b64}) format('truetype');}}"
            )
    return "".join(parts)


def pet_timeline(slot, tier):
    """Build one repeating timeline, restarting each state at its first frame."""
    sheet = BEAT[slot][tier] if slot in BEAT else [("idle", 1)]
    timeline = []
    for state, loops in sheet:
        ms = SLEEP_MS if slot == "night" else STATES[state][0]
        for _ in range(loops):
            timeline.extend((state, frame, duration) for frame, duration in enumerate(ms))
    return timeline


def pet_scene(x, y, slot, tier, freeze=None):
    """Display exactly one sprite frame using a shared macro-cycle clock."""
    timeline = pet_timeline(slot, tier)
    total = sum(duration for _, _, duration in timeline)
    begin = ""
    if freeze:
        elapsed = 0
        for state, frame, duration in timeline:
            if (state, frame) == freeze:
                begin = f' begin="{-((elapsed + duration / 2) / 1000):.3f}s"'
                break
            elapsed += duration
        else:
            raise ValueError(f"frame {freeze!r} is not present in this timeline")

    boundaries = []
    elapsed = 0
    for state, frame, duration in timeline:
        boundaries.append((elapsed, state, frame))
        elapsed += duration
    frames = dict.fromkeys((state, frame) for _, state, frame in boundaries)
    out = [f'<g transform="translate({x},{y})"><g class="pet-animated">']
    for state, frame in frames:
        changes = []
        previous = None
        for start, current_state, current_frame in boundaries:
            visible = int((state, frame) == (current_state, current_frame))
            if visible != previous:
                changes.append((start, visible))
                previous = visible
        times = ";".join(f"{start / total:.8f}" for start, _ in changes)
        values = ";".join(str(visible) for _, visible in changes)
        png = STATES[state][1][frame]
        out.append(
            f'<image opacity="{changes[0][1]}" width="{BOX[0]}" height="{BOX[1]}" '
            f'href="data:image/png;base64,{png}">'
            f'<animate attributeName="opacity" calcMode="discrete" '
            f'values="{values}" keyTimes="{times}" dur="{total}ms" '
            f'repeatCount="indefinite"{begin}/></image>'
        )
    static_frame = 3 if slot == "night" else 0
    png = STATES["idle"][1][static_frame]
    out.append(
        f'</g><image class="pet-static" width="{BOX[0]}" height="{BOX[1]}" '
        f'href="data:image/png;base64,{png}"/></g>'
    )
    return "".join(out)


def build_css():
    return f"""
    text {{ font-family:{MONO}; font-size:14px; }}
    .tb    {{ font-size:15px; }}
    .ok    {{ fill:{C["ok"]}; font-size:13.5px; opacity:0; animation:on .01s steps(1) forwards; }}
    .liv   {{ fill:{C["liv"]}; font-size:13.5px; }}
    .idline{{ fill:{C["desc"]}; font-size:13.5px; }}
    .idmeta{{ fill:{C["muted"]}; font-size:12.5px; }}
    .slab2 {{ font-size:11px; fill:{C["muted"]}; font-weight:600; letter-spacing:1.8; }}
    .scap  {{ font-size:11px; fill:{C["faint"]}; }}
    .hname {{ font-size:12.5px; fill:{C["title"]}; font-weight:600; }}
    .hval  {{ font-size:12px; fill:{C["muted"]}; font-variant-numeric:tabular-nums; }}
    .sfoot {{ font-size:11px; fill:{C["muted"]}; }}
    .lgn   {{ font-size:12px; fill:{C["desc"]}; font-weight:500; }}
    .bval  {{ font-size:15px; fill:{C["title"]}; font-weight:700; font-variant-numeric:tabular-nums; }}
    .rv    {{ opacity:0; animation:on .01s steps(1) forwards; }}
    .hbar  {{ transform-box:fill-box; transform-origin:left center; animation:growx .45s ease-out backwards; }}
    @keyframes on    {{ to {{ opacity:1; }} }}
    @keyframes growx {{ from {{ transform:scaleX(0); }} }}
    .pet-static {{ display:none; }}
    @media (prefers-reduced-motion: reduce) {{
      .pet-animated {{ display:none; }}
      .pet-static {{ display:inline; }}
      * {{ animation: none !important; }}
      .ok, .rv {{ opacity:1; }}
      .hbar {{ animation:none; }}
    }}
    """


def titlebar(s, y, cmd, caption):
    s.append(
        f'<rect x="{CARD_X}" y="{y}" width="{CARD_W}" height="{TB_H}" rx="{R}" '
        f'fill="{C["titlebar"]}" stroke="{C["border"]}"/>'
    )
    for i, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]):
        s.append(f'<circle cx="{24 + i * 18}" cy="{y + 19}" r="5.5" fill="{c}"/>')
    s.append(
        f'<text class="tb" x="86" y="{y + 25.2}">'
        f'<tspan fill="{C["user"]}" font-weight="700">acfufu@github</tspan>'
        f'<tspan fill="{C["muted"]}"> ~ % </tspan>'
        f'<tspan fill="{C["title"]}">{esc(cmd)}</tspan></text>'
    )
    s.append(
        f'<text class="tb" x="{CARD_X + CARD_W - 20}" y="{y + 25.2}" fill="{C["muted"]}" '
        f'text-anchor="end">{esc(caption)}</text>'
    )


def _text_px(s, unit):
    """Estimate rendered monospace width in px (wide CJK glyphs ≈ 1.67× ASCII)."""
    return sum(unit * 1.67 if ord(ch) > 0x2E80 else unit for ch in s)


def layout_legend(w, items, gap=22):
    """Measure dot-legend flow into rows within width w (12px Plex Mono dialect)."""
    line, rows, end_x = [], [], 0
    for name, pct, color in items:
        s_pct = "" if pct is None else f"{pct:.1f}%"
        iw = 12 + _text_px(name, 7.2) + ((7.2 + _text_px(s_pct, 7.2)) if s_pct else 0)
        px = end_x + gap if line else 0
        if line and px + iw > w:
            rows.append(line)
            line, px = [], 0
        line.append((px, name, s_pct, color))
        end_x = px + iw
    if line:
        rows.append(line)
    return rows


def fit_lang_legend(w, langs, linguist, muted, more_tpl, max_rows=2):
    """Lay out language legend rows, folding tail entries only if > max_rows."""
    items = [(n, p, linguist.get(n, muted)) for n, p in langs]
    rows = layout_legend(w, items)
    if len(rows) <= max_rows or len(items) <= 2:
        return rows
    for keep in range(len(items) - 2, 0, -1):
        rest = items[keep:]
        folded = items[:keep] + [(more_tpl.format(k=len(rest)),
                                  sum(p for _, p, _ in rest), muted)]
        rows = layout_legend(w, folded)
        if len(rows) <= max_rows:
            return rows
    return rows


def fit_tp_foot(w, shown, fold, T):
    """Format third-party footnote so it never overflows the right column width."""
    if fold:
        tpl = T["tp_foot_fold"] if len(fold) == 1 else T["tp_foot_fold_pl"]
        return tpl.format(k=len(fold), m=sum(v["prs"] for _, v in fold))
    patched = [f"{name.split('/')[1]} {v['patches']}"
               for name, v in shown if v["patches"]]
    if not patched:
        return T["tp_foot_short"].split(" · ")[0]
    full = T["tp_foot"].format(detail=" · ".join(patched))
    if _text_px(full, 6.6) <= w:
        return full
    short = T["tp_foot_short"].format(detail=" · ".join(patched))
    if _text_px(short, 6.6) <= w:
        return short
    for keep in range(len(patched) - 1, 0, -1):
        tail = T["tp_foot_more"].format(k=len(patched) - keep)
        cand = T["tp_foot_short"].format(detail=" · ".join(patched[:keep] + [tail]))
        if _text_px(cand, 6.6) <= w:
            return cand
    return T["tp_foot_short"].format(detail=patched[0])


def card_rect(s, y, h):
    s.append(
        f'<rect x="{CARD_X}" y="{y}" width="{CARD_W}" height="{h}" rx="{R}" '
        f'fill="{C["card"]}" stroke="{C["border"]}"/>'
    )


def build(theme, zh=False, slot="day", tier="calm", freeze=None):
    global C
    C = LIGHT if theme == "light" else DARK
    T = dict(STR["zh"] if zh else STR["en"])
    pet_mood = MOOD.get((slot, tier), MOOD[(slot, "calm")])[1 if zh else 0]
    ST = load_gh_stats()
    baked = datetime.now(CST).strftime("%H:%M") + "+08"
    slot_disp = SLOT_ZH[slot] if zh else slot

    s = []
    s.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" '
        f'role="img" aria-label="{T["aria"]}">'
    )
    s.append(f"<style>{font_face_css() + build_css()}</style>")

    # Single unified terminal shell
    card_rect(s, 2, H - 4)
    titlebar(s, 2, "whoami --stats", T["tb_cap"])

    # ---- Top band (y=40..194): Blossom HD sprite + high-signal identity ----
    s.append(pet_scene(20, 45, slot, tier, freeze))
    tx = 20 + BOX[0] + 30  # 194
    id_lines = [
        ("liv", f'[WHO] <tspan fill="{C["title"]}" font-weight="700" font-size="15">'
                f'{esc(T["who_title"])}</tspan>'),
        ("idline", f'<tspan fill="{C["ok"]}">[STACK]</tspan> {esc(T["stack_val"])}'),
        ("idline", f'<tspan fill="{C["ok"]}">[ROOTS]</tspan> {esc(T["roots_val"])}'),
        ("liv", f'[PET] {esc(T["pet_prefix"] + pet_mood)}'),
        ("idmeta", f'<tspan fill="{C["green"]}" font-weight="600">[ OK ]</tspan> '
                   f'{esc(T["id_meta"].format(followers=ST["followers"], repos=ST["repos"], slot=slot_disp, baked=baked))}'),
    ]
    for i, (cls, body) in enumerate(id_lines):
        s.append(f'<text class="{cls}" x="{tx}" y="{67 + i * 25}">{body}</text>')

    # Horizontal divider between identity band and GitHub stats band
    s.append(
        f'<line x1="{PAD2}" y1="{BAND_DIV_Y}" x2="{RIGHT}" y2="{BAND_DIV_Y}" '
        f'stroke="{C["border"]}" stroke-width="1" opacity="0.55"/>'
    )

    # ---- Bottom band (y=194..386): Compact GitHub stats ----
    # Left column: 4 high-impact metrics + private/30d footnote
    s.append(
        f'<text class="rv slab2" x="{PAD2}" y="{STATS_TOP}" style="animation-delay:.15s">'
        f'{esc(T["gh_label"])}</text>'
    )
    for i, (ico, lab, key) in enumerate(T["stats_rows"]):
        ry = 246 + i * 29
        dly = f"animation-delay:{.22 + i * .07:.2f}s"
        gph = NF["glyphs"][ico]
        s.append(
            f'<g class="ok" style="{dly}">'
            f'<g transform="translate({PAD2},{ry}) scale({NF_S:.5f},-{NF_S:.5f})">'
            f'<path d="{gph["d"]}" fill="{C["user"]}"/></g>'
            f'<text x="42" y="{ry}" fill="{C["desc"]}">{esc(lab)}</text></g>'
        )
        s.append(
            f'<text class="rv bval" x="432" y="{ry}" text-anchor="end" style="{dly}">'
            f'{fmt(ST[key])}</text>'
        )
    priv = T["priv_foot"].format(priv=fmt(ST["priv"]), merged_30=fmt(ST["merged_30"]))
    s.append(
        f'<text class="rv sfoot" x="{PAD2}" y="368" style="animation-delay:.58s">'
        f'<tspan fill="{C["green"]}" font-weight="600">[ OK ]</tspan> {esc(priv)}</text>'
    )

    # Vertical divider
    s.append(
        f'<line x1="452" y1="206" x2="452" y2="374" '
        f'stroke="{C["border"]}" stroke-width="1" opacity="0.55"/>'
    )

    # Right column: Third-party top-3 bars + commit-weighted language bar
    def render_legend(x, y, rows, delay0=0.85):
        ly = y
        for ln in rows:
            for px, name, s_pct, color in ln:
                s.append(
                    f'<circle cx="{x + px + 4.5:.1f}" cy="{ly - 4:.1f}" r="4.5" '
                    f'fill="{color}" style="animation-delay:{delay0:.2f}s" class="rv"/>'
                )
                tail = f'<tspan fill="{C["muted"]}"> {s_pct}</tspan>' if s_pct else ""
                s.append(
                    f'<text class="rv lgn" x="{x + px + 14:.1f}" y="{ly}" '
                    f'style="animation-delay:{delay0 + .05:.2f}s">'
                    f'{esc(name)}{tail}</text>'
                )
            ly += 18

    shown, fold = ST["tp"][:TP_MAX], ST["tp"][TP_MAX:]
    bar_x0, bar_x1 = RX + 116, RIGHT - 34  # dedicated 34px slot for right-aligned count
    maxv = max((v["prs"] + v["patches"] for _, v in shown), default=1)
    s.append(
        f'<text class="rv slab2" x="{RX}" y="{STATS_TOP}" style="animation-delay:.25s">'
        f'{esc(T["tp_label"].format(n=ST["merged_tp"]))}</text>'
    )
    s.append(
        f'<text class="rv scap" x="{RIGHT}" y="{STATS_TOP}" text-anchor="end" '
        f'style="animation-delay:.25s">'
        f'{esc(T["cap_tp"].format(tot=fmt(ST["upstream"] + ST["merged_tp"]), m=len(ST["tp"])))}</text>'
    )
    for i, (name, v) in enumerate(shown):
        by = 224 + i * TP_STEP
        color = REPO_PAL[i % len(REPO_PAL)]
        w_pr = (v["prs"] / maxv) * (bar_x1 - bar_x0)
        w_pa = (v["patches"] / maxv) * (bar_x1 - bar_x0)
        s.append(
            f'<text class="rv hname" x="{RX}" y="{by + 9.2}" '
            f'style="animation-delay:{.30 + i * .07:.2f}s">{esc(name.split("/")[1])}</text>'
        )
        s.append(
            f'<rect x="{bar_x0}" y="{by}" width="{bar_x1 - bar_x0}" height="9" rx="3" '
            f'fill="{C["track"]}"/>'
        )
        if w_pr > 0:
            s.append(
                f'<rect class="hbar" x="{bar_x0}" y="{by}" width="{w_pr:.1f}" height="9" rx="3" '
                f'fill="{color}" style="animation-delay:{.35 + i * .07:.2f}s"/>'
            )
        if w_pa > 0:
            s.append(
                f'<rect class="hbar" x="{bar_x0 + w_pr:.1f}" y="{by}" width="{w_pa:.1f}" '
                f'height="9" rx="3" fill="{color}" opacity="0.28" '
                f'style="animation-delay:{.42 + i * .07:.2f}s"/>'
            )
        s.append(
            f'<text class="rv hval" x="{RIGHT}" y="{by + 9.0}" text-anchor="end" '
            f'style="animation-delay:{.40 + i * .07:.2f}s">{v["prs"] + v["patches"]}</text>'
        )

    foot_y = 224 + max(len(shown) - 1, 0) * TP_STEP + 23
    foot = fit_tp_foot(RIGHT - RX, shown, fold, T)
    s.append(
        f'<text class="rv sfoot" x="{RX}" y="{foot_y}" '
        f'style="animation-delay:.58s">{esc(foot)}</text>'
    )

    # Languages: single stacked bar + dot legend, bottom-anchored at LG_BOTTOM=372
    avail_h = LG_BOTTOM - (foot_y + 12)
    max_rows = 2 if avail_h >= 67 else 1
    lg_rows = fit_lang_legend(
        RIGHT - RX, ST["langs"], LINGUIST, C["muted"], T["lg_more"], max_rows=max_rows
    )
    block_h = 49 + 18 * (max(len(lg_rows), 1) - 1)  # 49 for 1 row, 67 for 2 rows
    div_y = LG_BOTTOM - block_h
    s.append(
        f'<line x1="{RX}" y1="{div_y}" x2="{RIGHT}" y2="{div_y}" '
        f'stroke="{C["track"]}" stroke-width="1"/>'
    )
    lg_y = div_y + 15
    s.append(
        f'<text class="rv slab2" x="{RX}" y="{lg_y}" style="animation-delay:.64s">'
        f'{esc(T["lg_label"])}</text>'
    )
    s.append(
        f'<text class="rv scap" x="{RIGHT}" y="{lg_y}" text-anchor="end" '
        f'style="animation-delay:.64s">'
        f'{esc(T["cap_lg"].format(commits=fmt(ST["commits"])))}</text>'
    )
    s.append(
        f'<defs><clipPath id="lgbar{theme}"><rect x="{RX}" y="{lg_y + 8}" '
        f'width="{RIGHT - RX}" height="9" rx="3"/></clipPath></defs>'
        f'<g clip-path="url(#lgbar{theme})">'
    )
    cx = RX
    for i, (name, pct) in enumerate(ST["langs"]):
        w = (pct / 100) * (RIGHT - RX)
        w = max(w, 2) if i < len(ST["langs"]) - 1 else (RIGHT - cx)
        s.append(
            f'<rect class="hbar" x="{cx:.1f}" y="{lg_y + 8}" width="{max(w, 0.5):.1f}" '
            f'height="9" fill="{LINGUIST.get(name, C["muted"])}" '
            f'style="animation-delay:{.70 + i * .06:.2f}s"/>'
        )
        cx += w
    s.append("</g>")
    render_legend(RX, lg_y + 34, lg_rows)

    s.append("</svg>")
    return animate_card("\n".join(s), "profile", theme)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, default=None,
                    help="default: assets/ (use preview dirs for scratch)")
    ap.add_argument("--slot", choices=("morning", "day", "evening", "night"),
                    default=None, help="bake this beat sheet instead of the "
                    "Asia/Shanghai clock slot (preview/forensics)")
    ap.add_argument("--tier", choices=TIERS, default=None,
                    help="bake this intensity tier instead of data/mood.json "
                    "(preview/forensics)")
    ap.add_argument("--freeze", type=str, default=None, metavar="STATE,FRAME",
                    help="pin the pet at overlay state STATE frame FRAME "
                         "(e.g. waving,1; screenshot forensics)")
    ap.add_argument("--if-gh-changed", action="store_true",
                    help="force-refresh GitHub stats; regenerate SVGs only if stats changed or files missing")
    a = ap.parse_args()
    freeze = None
    if a.freeze:
        st, fr = a.freeze.split(",")
        if st not in STATES:
            ap.error(f"--freeze state must be one of {', '.join(STATES)}")
        freeze = (st, int(fr))
    slot = a.slot or current_slot()
    tier = a.tier or load_tier()
    if freeze and freeze[0] != "idle":
        cast = {s for s, _ in BEAT[slot][tier]} if slot in BEAT else set()
        if freeze[0] not in cast:
            ap.error(f"--freeze {freeze[0]} is not cast by the {slot}/{tier} beat sheet")
    out = a.out_dir or OUT
    out.mkdir(parents=True, exist_ok=True)
    targets = [
        (theme, zh, out / (f"profile-zh-{theme}.svg" if zh else f"profile-{theme}.svg"))
        for theme in ("dark", "light")
        for zh in (False, True)
    ]
    if a.if_gh_changed:
        prev = _read_cached_stats()
        cur = load_gh_stats(force=True)
        missing = any(not p.exists() for _, _, p in targets)
        if prev is not None and not missing and _canonical_json(prev) == _canonical_json(cur):
            print("gh_stats unchanged; skipping profile SVG regeneration")
            return
    print(f"slot={slot} tier={tier}")
    for theme, zh, p in targets:
        p.write_text(build(theme, zh, slot=slot, tier=tier, freeze=freeze))
        print(f"wrote {p} ({p.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
