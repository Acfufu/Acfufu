# Acfufu

[English](README.md) · **简体中文** · [项目](#项目) · [AI Token 用量](#ai-token-用量) · [留言墙](#留言墙) · [@codefufuai](https://github.com/codefufuai)

AI 工程师与全栈开发者，专注构建 **AI Coding / Harness Agent 工作流**、本地优先开发者工具与大模型用量可观测体系（主力语言 **JavaScript、Python、Swift、Rust、Go**）。自本科起积累了扎实的 ML/DL 与应用 AI 工程实践，涵盖 3D 视觉（**MVSNet**）、**推荐系统**、**多模态大模型微调**与 **Hybrid RAG** 系统开发；同时维护自动化协作 Agent 账号 [@codefufuai](https://github.com/codefufuai)。

<!-- PROFILE_CARD:START -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-zh-dark.svg?v=1796778003">
  <source media="(prefers-color-scheme: light)" srcset="assets/profile-zh-light.svg?v=1796778003">
  <img src="assets/profile-zh-dark.svg?v=1796778003" width="100%" alt="Acfufu GitHub 个人画像卡（含像素宠物 Blossom）：近一年 5,182 次贡献、2,595 次公开提交与 2,364 次私库提交，累计 66 个合并 PR（含 47 个第三方 PR：TokenTracker, MaaPilot, zeqi, token-monitor）；主力语言 JavaScript 54.1%, Python 28.9%, Swift 6.2%, Rust 5.6%, Go 4.6%。">
</picture>
<!-- PROFILE_CARD:END -->

## 项目

### 代表作

- **[zcode-prism](https://github.com/Acfufu/zcode-prism)** · `JavaScript / CDP / macOS` — 面向 Apple Silicon ZCode Desktop 的零依赖无侵入增强套件：双域光学主题、配额与缓存遥测、1M 上下文仪表、`/compact` 诊断与双语思考字幕。
- **[LazyZCode](https://github.com/Acfufu/lazyzcode)** · `JavaScript / ZCode 插件与 CLI` — 编程 Agent 工作流纪律层（`lzy`），用于规划任务、留存验证证据并接续未完成工作。
- **[Radar](https://github.com/Acfufu/Radar)** · `Swift / macOS` — macOS 原生工作台，集中追踪 Claude Code Radar、Codex Radar 与 SWE-bench Verified 快照。
- **[oncall-agent](https://github.com/Acfufu/oncall-agent)** · `Go / Hybrid RAG & Prometheus` — 只读故障诊断工作台（Go + Gin + Qdrant），基于 Runbook 与监控指标产出保留来源快照的带引用诊断报告。
- **[README Showcase](https://github.com/Acfufu/readme-showcase)** · `Python / Agent Skill` — 面向 Codex、Claude Code 与 OpenCode 的 GitHub README 设计 Skill，基于仓库事实重构文案与视觉素材。

### 近期更新

<!-- RECENT_PROJECTS:START -->
- **[repo-governance-kit](https://github.com/Acfufu/repo-governance-kit)** · `JavaScript` · *更新于 2026-12-08* — Zero-dependency cross-repository AI engineering governance toolkit & multi-agent skill bundle
- **[dsh-wiki](https://github.com/Acfufu/dsh-wiki)** · `Python / HTML` · *更新于 2026-11-10* — 面向 DeepSeek Harness 的纯本地仓库 Wiki 插件，由 Agent 生成、附带 path:line 源码引用且零上传。
- **[alas-launcher](https://github.com/Acfufu/alas-launcher)** · `Rust / Tauri` · *更新于 2026-11-09* — 基于 Tauri 的 AzurLaneAutoScript 跨平台桌面启动器，支持 macOS / Windows / Linux 一键运行。
<!-- RECENT_PROJECTS:END -->

<details>
<summary>更多项目</summary>

- **[reach-guard](https://github.com/Acfufu/reach-guard)** · `Python / CLI` — 面向 Agent-Reach 及上游命令行工具的 Python 包装层，提供串行锁、请求节流、配额与熔断保护。
- **[dsh-desktop](https://github.com/Acfufu/dsh-desktop)** · `JavaScript / Rust (Tauri v2)` — 基于 Tauri v2 的 DeepSeek Harness macOS 原生桌面壳，以轻量 Rust 管道封装 Web GUI。
- **[phoenix-cycling-18weapons](https://github.com/Acfufu/phoenix-cycling-18weapons)** · `JavaScript / Canvas` — 零依赖单文件 Canvas 街机小游戏，含 4 模式 × 4 画风与程序化国风音频。
- **[Gull Arcade](https://github.com/Acfufu/gull-arcade)** · `HTML / Canvas` — 三款海鸥骑自行车的离线 HTML5 Canvas 小游戏。

</details>

### 开源贡献

<!-- OSS_SUMMARY:START -->
累计 **66 个合并 PR**（向 **5** 个第三方仓库合并 **47 个 PR**、贡献 **62 次上游补丁提交**），主力贡献包括 [TokenTracker](https://github.com/xiufengsun/TokenTracker)（42 PR）、[MaaPilot](https://github.com/mansicer/MaaPilot)（2 PR）、[zeqi](https://github.com/banbanzhige/zeqi)（1 PR）、[token-monitor](https://github.com/Javis603/token-monitor)（1 PR）。
<!-- OSS_SUMMARY:END -->

<details>
<summary>精选 Pull Requests</summary>

- **[TokenTracker #1014](https://github.com/xiufengsun/TokenTracker/pull/1014)** · `已合并` — 修复提供方字段更名导致的 ZCode 历史用量遗漏。
- **[OpenChamber #6060](https://github.com/openchamber/openchamber/pull/6060)** · `已合并` — 解锁失败后自动恢复密码输入框焦点。
- **[tokscale #28](https://github.com/Javis603/tokscale/pull/28)** · `开放中` — 将 WorkBuddy AI 与 WorkBuddy 的用量分开统计。
- **[MaaMacGui #168](https://github.com/MaaAssistantArknights/MaaMacGui/pull/168)** · `开放中` — 新增可选的登录时启动功能，提供登录项状态与恢复操作。

</details>

[本主页源码](https://github.com/Acfufu/Acfufu) · [查看全部仓库](https://github.com/Acfufu?tab=repositories)

## AI Token 用量

本机 Magpie 总账聚合的 AI 编程活动记录，涵盖多款 Coding Agent 与模型的实时用量、估算成本与贪吃蛇活跃热力图。

<!-- TOKEN_SECTION:START -->
累计 **83.6B tokens** · 估算成本 **\$17.5K** · **549K+ 次调用**（自 2026-03 起）· 主力工具：**ZCode** (48.6%)、**Codex** (30.7%)、**OpenCode** (9.7%)、**Claude Code** (4.8%)、**Qoder** (3.5%) · 更新于 2026-12-09

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="token-stats-zh-dark.svg?v=1796778003">
  <source media="(prefers-color-scheme: light)" srcset="token-stats-zh-light.svg?v=1796778003">
  <img src="token-stats-zh-dark.svg?v=1796778003" width="100%" alt="Acfufu AI Token 用量看板：累计 83.6B tokens、估算成本 $17.5K、549K+ 次调用，缓存命中 91%，单日峰值 2026-08-05 (3.3B)；主要工具 ZCode 48.6%, Codex 30.7%, OpenCode 9.7%, Claude Code 4.8%, Qoder 3.5%；高频模型 GLM-5.3 Flash 38.5%, GPT-5.6 Sol 14.6%, DeepSeek V4 Flash 7.8%, DeepSeek V4.1 Flash 7.7%, GPT-5.6 Luna 6.8%（更新于 2026-12-09）。">
</picture>

<details>
<summary>结构化指标明细（纯文本数据镜像，便于检索与无障碍阅读）</summary>

#### GitHub 活跃与开源统计

| 指标 | 数值 |
| :--- | :--- |
| 近一年总贡献 | 5,182 |
| 公开提交 / 私库提交 | 2,595 / +2,364 |
| 累计合并 PR（近 30 天） | 66（9） |
| 第三方合并 PR / 上游补丁提交 | 47 / 62 |
| 关注者 / 公开原创仓库 | 87 / 50 |
| 公开提交语言分布 | JavaScript 54.1%, Python 28.9%, Swift 6.2%, Rust 5.6%, Go 4.6%, Other 0.7% |
| 第三方贡献仓库 | xiufengsun/TokenTracker（42 PR / 55 补丁提交）、mansicer/MaaPilot（2 PR / 4 补丁提交）、banbanzhige/zeqi（1 PR / 2 补丁提交）、Javis603/token-monitor（1 PR / 1 补丁提交）、openchamber/openchamber（1 PR / 0 补丁提交） |

#### AI Token 用量总览（数据源：Magpie 总账）

| 指标 | 数值 |
| :--- | :--- |
| 累计 Token / 估算成本 | 83.6B / \$17.5K |
| 调用次数 / 统计起始 | 549,432 / 2026-03 |
| 输入 / 输出 / 缓存读 / 缓存写 | 6.6B / 366.2M / 76.4B（91.5%） / 160.3M |
| 单日峰值 / 今日用量 | 2026-08-05（3.3B） / 436.9M |
| 工具总数 / 模型总数 | 12 / 80 |
| 最近同步日期 | 2026-12-09 |

#### 按工具分布

| 工具 | 用量 | 占比 |
| :--- | :--- | :--- |
| ZCode | 40.6B | 48.6% |
| Codex | 25.6B | 30.7% |
| OpenCode | 8.1B | 9.7% |
| Claude Code | 4.0B | 4.8% |
| Qoder | 3.0B | 3.5% |
| WorkBuddy | 1.5B | 1.8% |
| Antigravity | 697.8M | 0.8% |
| DeepSeek Harness | 33.6M | 0.04% |

#### 高频模型 Top 10

| 模型 | 用量 | 占比 |
| :--- | :--- | :--- |
| GLM-5.3 Flash | 32.2B | 38.5% |
| GPT-5.6 Sol | 12.2B | 14.6% |
| DeepSeek V4 Flash | 6.5B | 7.8% |
| DeepSeek V4.1 Flash | 6.4B | 7.7% |
| GPT-5.6 Luna | 5.7B | 6.8% |
| MiniMax M2.7 | 4.0B | 4.8% |
| GPT-6.1 Sol | 3.3B | 4.0% |
| GLM-5.3 | 2.8B | 3.4% |
| efficient | 1.8B | 2.1% |
| GPT-5.5 | 1.3B | 1.6% |

</details>
<!-- TOKEN_SECTION:END -->

## 留言墙

通过预填 GitHub Issue 留一句话 —— **[留一句](https://github.com/Acfufu/Acfufu/issues/new?title=wall%7Cyour+message+here&body=1.+Replace+%60your+message+here%60+in+the+title+with+your+message+%28keep+the+%60wall%7C%60+prefix%29.%0A2.+Submit+-+it+appears+here+within+a+minute+and+the+issue+closes+automatically.)**（提交后约 1 分钟自动上墙并关闭 Issue）。

<!-- WALL:START -->
- **[@Acfufu](https://github.com/Acfufu)**：wall initialized *（Sep 7）*
<!-- WALL:END -->
