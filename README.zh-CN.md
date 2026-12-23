# Acfufu

[English](README.md) · **简体中文** · [项目](#项目) · [AI Token 用量](#ai-token-用量) · [留言墙](#留言墙) · [@codefufuai](https://github.com/codefufuai)

AI 工程师与全栈开发者，专注构建 **AI Coding / Harness Agent 工作流**、本地优先开发者工具与大模型用量可观测体系（主力语言 **JavaScript、Python、Swift、Rust、Go**）。自本科起积累了扎实的 ML/DL 与应用 AI 工程实践，涵盖 3D 视觉（**MVSNet**）、**推荐系统**、**多模态大模型微调**与 **Hybrid RAG** 系统开发；同时维护自动化协作 Agent 账号 [@codefufuai](https://github.com/codefufuai)。

<!-- PROFILE_CARD:START -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-zh-dark.svg?v=1798059889">
  <source media="(prefers-color-scheme: light)" srcset="assets/profile-zh-light.svg?v=1798059889">
  <img src="assets/profile-zh-dark.svg?v=1798059889" width="100%" alt="Acfufu GitHub 个人画像卡（含像素宠物 Blossom）：近一年 6,033 次贡献、3,096 次公开提交与 2,413 次私库提交，累计 127 个合并 PR（含 106 个第三方 PR：cn-law-files, TokenTracker, lean-cn-law, zeqi）；主力语言 JavaScript 50.0%, Python 33.5%, Swift 5.2%, Rust 4.9%, Go 3.8%。">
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
- **[alas-launcher](https://github.com/Acfufu/alas-launcher)** · `Rust / Tauri` · *更新于 2026-12-21* — 基于 Tauri 的 AzurLaneAutoScript 跨平台桌面启动器，支持 macOS / Windows / Linux 一键运行。
- **[repo-governance-kit](https://github.com/Acfufu/repo-governance-kit)** · `JavaScript` · *更新于 2026-12-08* — 零依赖跨仓库 AI 工程治理工具集与多 Agent Skill 套件。
- **[dsh-wiki](https://github.com/Acfufu/dsh-wiki)** · `Python / HTML` · *更新于 2026-11-10* — 面向 DeepSeek Harness 的纯本地仓库 Wiki 插件，由 Agent 生成、附带 path:line 源码引用且零上传。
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
累计 **127 个合并 PR**（向 **10** 个第三方仓库合并 **106 个 PR**、贡献 **237 次上游补丁提交**），主力贡献包括 [cn-law-files](https://github.com/lean-cn-law/cn-law-files)（22 PR）、[TokenTracker](https://github.com/xiufengsun/TokenTracker)（43 PR）、[lean-cn-law](https://github.com/lean-cn-law/lean-cn-law)（30 PR）、[zeqi](https://github.com/banbanzhige/zeqi)（4 PR）。
<!-- OSS_SUMMARY:END -->

<details>
<summary>精选 Pull Requests</summary>

<!-- SELECTED_PRS:START -->
- **[cn-law-files #92](https://github.com/lean-cn-law/cn-law-files/pull/92)** · `已合并` — flk_batch: 新增批量同版官方原文脚本，automerge 改为逐 PR 记账
- **[lean-cn-law #3608](https://github.com/lean-cn-law/lean-cn-law/pull/3608)** · `已合并` — feat(constitution): 登记宪法既有深度模型到语义覆盖（第58、60、61、64、67、89、101、124条）
- **[TokenTracker #934](https://github.com/xiufengsun/TokenTracker/pull/934)** · `已合并` — 在用量限额面板接入豆包桌面端订阅额度窗口。
- **[OrbitOS #241](https://github.com/codehubbers/OrbitOS/pull/241)** · `已合并` — 为登录错误提示补充无障碍播报并将密码显隐开关改为语义按钮。
- **[tokscale #28](https://github.com/Javis603/tokscale/pull/28)** · `开放中` — 将 WorkBuddy AI 与 WorkBuddy 的用量分开统计。
- **[macroflow-copilot #1](https://github.com/XingYe-Meow/macroflow-copilot/pull/1)** · `开放中` — feat(notifications): add signed Feishu post-close summary notifications
<!-- SELECTED_PRS:END -->

</details>

[本主页源码](https://github.com/Acfufu/Acfufu) · [查看全部仓库](https://github.com/Acfufu?tab=repositories)

## AI Token 用量

本机 Magpie 总账聚合的 AI 编程活动记录，涵盖多款 Coding Agent 与模型的实时用量、估算成本与贪吃蛇活跃热力图。

<!-- TOKEN_SECTION:START -->
累计 **126.8B tokens** · 估算成本 **\$17.8K** · **1004K+ 次调用**（自 2026-03 起）· 主力工具：**ZCode** (32.8%)、**Codex** (20.2%)、**Local** (18.9%)、**Qoder** (15.4%)、**OpenCode** (6.4%) · 更新于 2026-12-23

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="token-stats-zh-dark.svg?v=1798059889">
  <source media="(prefers-color-scheme: light)" srcset="token-stats-zh-light.svg?v=1798059889">
  <img src="token-stats-zh-dark.svg?v=1798059889" width="100%" alt="Acfufu AI Token 用量看板：累计 126.8B tokens、估算成本 $17.8K、1004K+ 次调用，缓存命中 88%，单日峰值 2026-12-22 (16.5B)；主要工具 ZCode 32.8%, Codex 20.2%, Local 18.9%, Qoder 15.4%, OpenCode 6.4%；高频模型 efficient 28.6%, GLM-5.3 Flash 25.8%, GPT-5.6 Sol 9.6%, DeepSeek V4.1 Flash 5.3%, DeepSeek V4 Flash 5.1%（更新于 2026-12-23）。">
</picture>

<details>
<summary>结构化指标明细（纯文本数据镜像，便于检索与无障碍阅读）</summary>

#### GitHub 活跃与开源统计

| 指标 | 数值 |
| :--- | :--- |
| 近一年总贡献 | 6,033 |
| 公开提交 / 私库提交 | 3,096 / +2,413 |
| 累计合并 PR（近 30 天） | 127（68） |
| 第三方合并 PR / 上游补丁提交 | 106 / 237 |
| 关注者 / 公开原创仓库 | 91 / 52 |
| 公开提交语言分布 | JavaScript 50.0%, Python 33.5%, Swift 5.2%, Rust 4.9%, Go 3.8%, Other 2.5% |
| 第三方贡献仓库 | lean-cn-law/cn-law-files（22 PR / 97 补丁提交）、xiufengsun/TokenTracker（43 PR / 56 补丁提交）、lean-cn-law/lean-cn-law（30 PR / 36 补丁提交）、banbanzhige/zeqi（4 PR / 24 补丁提交）、codehubbers/OrbitOS（3 PR / 15 补丁提交）、mansicer/MaaPilot（2 PR / 4 补丁提交）、Javis603/token-monitor（1 PR / 1 补丁提交）、Scaloptic/.github（0 PR / 2 补丁提交）、Scaloptic/scaloptic（0 PR / 2 补丁提交）、openchamber/openchamber（1 PR / 0 补丁提交） |

#### AI Token 用量总览（数据源：Magpie 总账）

| 指标 | 数值 |
| :--- | :--- |
| 累计 Token / 估算成本 | 126.8B / \$17.8K |
| 调用次数 / 统计起始 | 1,004,158 / 2026-03 |
| 输入 / 输出 / 缓存读 / 缓存写 | 14.4B / 748.5M / 111.4B（87.9%） / 160.3M |
| 单日峰值 / 今日用量 | 2026-12-22（16.5B） / 608.1M |
| 工具总数 / 模型总数 | 15 / 89 |
| 最近同步日期 | 2026-12-23 |

#### 按工具分布

| 工具 | 用量 | 占比 |
| :--- | :--- | :--- |
| ZCode | 41.6B | 32.8% |
| Codex | 25.6B | 20.2% |
| Local | 24.0B | 18.9% |
| Qoder | 19.5B | 15.4% |
| OpenCode | 8.1B | 6.4% |
| Claude Code | 4.0B | 3.2% |
| Antigravity | 1.5B | 1.2% |
| WorkBuddy | 1.5B | 1.1% |

#### 高频模型 Top 10

| 模型 | 用量 | 占比 |
| :--- | :--- | :--- |
| efficient | 36.3B | 28.6% |
| GLM-5.3 Flash | 32.8B | 25.8% |
| GPT-5.6 Sol | 12.2B | 9.6% |
| DeepSeek V4.1 Flash | 6.7B | 5.3% |
| DeepSeek V4 Flash | 6.5B | 5.1% |
| GPT-5.6 Luna | 5.7B | 4.5% |
| dfmodel | 5.5B | 4.4% |
| MiniMax M2.7 | 4.0B | 3.2% |
| GPT-6.1 Sol | 3.3B | 2.6% |
| GLM-5.3 | 2.8B | 2.2% |

</details>
<!-- TOKEN_SECTION:END -->

## 留言墙

通过预填 GitHub Issue 留一句话 —— **[留一句](https://github.com/Acfufu/Acfufu/issues/new?title=wall%7Cyour+message+here&body=1.+Replace+%60your+message+here%60+in+the+title+with+your+message+%28keep+the+%60wall%7C%60+prefix%29.%0A2.+Submit+-+it+appears+here+within+a+minute+and+the+issue+closes+automatically.)**（提交后约 1 分钟自动上墙并关闭 Issue）。

<!-- WALL:START -->
- **[@Acfufu](https://github.com/Acfufu)**：wall initialized *（Sep 7）*
<!-- WALL:END -->
