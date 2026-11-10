# 3080 Brief

**30-second judgment, 80% in one picture**

[![CI](https://github.com/BobbyYue/3080-brief/actions/workflows/ci.yml/badge.svg)](https://github.com/BobbyYue/3080-brief/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Agent Skill](https://img.shields.io/badge/Agent_Skill-open_format-0B7A55.svg)](https://agentskills.io/)

[English](README.md) · [快速开始](#快速开始) · [直接阅读 HTML 案例](https://bobbyyue.github.io/3080-brief/examples/claude-code-session-value.html) · [最新版本](https://github.com/BobbyYue/3080-brief/releases/latest)

一个开源 **AI Agent Skill**：把源文档重建为读者视角的决策简报，包括 30 秒判断、一张可追溯的主线图、一个关键问题表和一条清晰故事线。它不修改源文档；宿主支持时，可新建飞书/Lark、Markdown、Word/docx 或自包含 HTML 格式的简报。

## 先看一个真实案例

[**直接阅读英文 HTML 简报 →**](https://bobbyyue.github.io/3080-brief/examples/claude-code-session-value.html) · [阅读原文章](https://claude.com/resources/articles/maximizing-the-value-of-your-claude-code-sessions) · [案例说明](docs/examples/claude-code-session-value.md)

仍以 Anthropic 的《Maximizing the value of your Claude Code sessions》为例，使用 3080 Brief 配置修订 35（已发布为 v0.14.0），于 2026 年 10 月 23 日重新生成英文 HTML 简报。开头是核心判断、主线图和关键问题表；后面的六个正文章节解释会话成本、缓存机制、上下文选择、命令区别和子任务的取舍。点击下方预览即可阅读完整文章，无需下载或登录。本次 v0.16.0 的 Skill 更新保留这篇案例原样。

[![重新生成的英文 HTML 简报中的主线图](docs/assets/claude-code-session-value-preview.png)](https://bobbyyue.github.io/3080-brief/examples/claude-code-session-value.html)

## 你会得到什么

| 读者的问题 | 3080 Brief 的产出 |
| --- | --- |
| 最重要的判断是什么？ | **一句话**：一个核心判断，加 1–3 行证据、行动或边界 |
| 信息之间是什么关系？ | **一张图**：覆盖至少 80% 的价值加权、非附录主张 |
| 读完最可能追问什么？ | **一个表**：回答关键问题 |
| 原文逻辑到底是什么？ | **一条线**：按读者视角重新组织原文故事线 |

源文档保持不变，Skill 会另外创建一份新简报。

## 快速开始

### 1. 安装完整 Skill 目录

把下面这段话发给任何支持 Agent Skills 的 Agent：

```text
请安装 https://github.com/BobbyYue/3080-brief 中的 Agent Skill，
使用完整子目录 skills/3080-brief，并注册到你的正式 Skill 目录。
随后检查我目标输出所需的依赖；如有缺失，请一次性展示完整清单和影响，并只询问一次是否安装。
```

也可以手动安装：

```bash
git clone --depth 1 https://github.com/BobbyYue/3080-brief.git
cp -R ./3080-brief/skills/3080-brief "<YOUR_AGENT_SKILLS_DIR>/3080-brief"
```

必须复制完整目录，不能只复制 `SKILL.md`。如果 Agent 文档有要求，安装后重新加载或重启。

### 2. 提供源文档和明确要求

```text
请使用 $3080-brief，把这份文档新建为读者视角决策简报。
保持源文档不变，输出格式跟随输入格式。
最终返回生成结果链接或文件，并说明验收状态。
```

也可以自然语言触发：

```text
请基于这份方案新建一份简报：30 秒看懂结论，
一张图覆盖核心逻辑，再用一个表回答读者最关心的问题。
```

## 为什么使用

- **读者视角：** 围绕读者需要理解、信任、判断和行动的信息重建内容。
- **提炼核心价值：** 从背景噪音中抽出关键结论、证据、风险和下一步。
- **理清故事线：** 把零散或技术化的原文组织成一条连贯论证。
- **表达具体：** 需要说明价值的标题、章节名和开场结论直接写清对象和原文支持的结果，不用方法名或空泛价值词代替。
- **首屏信息完整：** 检查开头是否回答这位读者的关键问题，以及每一项影响判断的核心结论能否直接从图中读懂。
- **用图表达关系：** 飞书和 HTML 共用一套明确构图、可见证据数值、主题和语义色。HTML 额外内置离线图表/图解素材库和可审计的原生 SVG 回退，避免一张图退化为“方框加文字”。
- **可靠交付：** 保持源文不变、重要主张可追溯、格式跟随，并验收最终产物。

## 安装方式

<details>
<summary><strong>让 Agent 安装并检查依赖</strong></summary>

如果 Agent 支持从 GitHub 安装 Skill，可以发送完整指令：

```text
请安装 https://github.com/BobbyYue/3080-brief 中的 Agent Skill，
使用完整子目录 skills/3080-brief，并注册到你的正式 Skill 目录。
随后检查我目标输出所需的依赖，向我一次性展示全部缺失项、来源、版本和安装影响，
并只询问一次是否全部安装或启用。如果我同意，请处理清单中的所有项目，不要逐项重复申请。
飞书输出还需要把 beautiful-feishu-whiteboard 作为独立 Skill 注册，并启用宿主可实际执行的
lark-doc 和 lark-whiteboard 工作流。仅加载 Skill 说明不代表能力可用。
如果我拒绝，保留 3080-brief，但保持对应输出路径为阻断状态。
```

</details>

<details>
<summary><strong>Windows PowerShell</strong></summary>

```powershell
git clone --depth 1 https://github.com/BobbyYue/3080-brief.git
Copy-Item -Recurse ./3080-brief/skills/3080-brief "<YOUR_AGENT_SKILLS_DIR>/3080-brief"
```

</details>

<details>
<summary><strong>Web 或桌面客户端导入</strong></summary>

下载[最新版本](https://github.com/BobbyYue/3080-brief/releases/latest)并解压，通过客户端的 Skill 导入入口上传 `skills/3080-brief`。除非客户端明确支持仓库子路径，否则不要上传仓库根目录。

</details>

`3080-brief` 遵循开放的 [Agent Skills](https://agentskills.io/) 文件夹格式。不同宿主的安装命令、注册目录、重新加载方式、程序执行和文档能力不同；可参考官方 [Client Showcase](https://agentskills.io/clients)。

## 兼容性与执行保障

| 宿主状态 | 能说明什么 |
| --- | --- |
| 可安装 | Agent 能发现完整 Skill 目录，尚不能说明产出质量。 |
| 核心流程已验证 | Agent 能运行基于原文证据的流程，以及 Markdown/docx、自包含 HTML 的离线检查。 |
| 飞书流程已验证 | 当前运行真实完成文档读写、原生可编辑白板插入与查询、线上预览和最终验收。 |

生产流程为：冻结非附录来源证据 → 预检 → 渲染完整初稿 → 独立执行一张图盲读 → HTML 额外执行几何检查与整页视觉复述 → Primary Blind Reader 复述，按条件升级 Technical/Decision Reader → 三位 Reviewer 独立审稿并全部通过 → 重新读取源文档和产物 → 验收。确认收到或执行计划不算最终交付。

已经审阅过的候选版本发生变化后，Skill 会分别计算来源、正文、核心视觉、桌面布局和移动端布局的哈希，只重跑真正受影响的检查和审阅，保留未受影响的 PASS 结果，并在分层回执验证通过后立即停止。来源或正文变化仍会重启完整审阅；只修复移动端布局不会。

Standard 和 Strict 的首个候选版本必须完成视觉复述、Blind Reader Replay 和三方独立审稿；后续修改执行经过验证的分层复核计划。只有用户明确要求 Fast 时，才允许以披露限制的自检代替独立盲读/审稿，并跳过全文 Blind Reader Replay。

<details>
<summary><strong>飞书/Lark 依赖与安装行为</strong></summary>

核心离线校验只需要 Python 3.9+，不依赖第三方 Python 包。自包含 HTML 只使用 Skill 内置字体和渲染素材，不加载外部脚本、字体或样式。飞书/Lark 输出额外需要：

- 可实际执行的 `lark-doc` 读写和 `lark-whiteboard` 查询/更新工作流；
- Node.js 20+；
- `@larksuite/cli` / `lark-cli` 1.0.60+；
- 隔离工具缓存中的 `@larksuite/whiteboard-cli` 0.2.11；
- [`beautiful-feishu-whiteboard`](https://github.com/zarazhangrui/beautiful-feishu-whiteboard) 1.1.1+；
- 飞书/Lark 登录和必要的文档权限。

缺失飞书依赖只阻断该输出路径。Skill 会先展示来源、版本、已知影响和拟执行动作，再申请用户许可；不会静默安装软件或授予账号权限。

</details>

## 开发验证

0.19.0 在原有审读中加入[答案、取舍和结束位置检查](skills/3080-brief/references/context-value.md#answer-selection-and-ending)：摘要和图要给出材料支持的答案或关系，并把关键条件放在旁边；泛泛提醒和待分析事项不能代替结果。第5版上下文检查会拦住缺项和未解决的问题，即使文字没有命中任何套话。来源、覆盖要求、审读轮次和已发布案例保持不变。

0.18.0 加入[扫读检查](skills/3080-brief/references/scan-reading.md)：检查开头、主图和问答表是否呈现关键答案及其成立条件，正文是否保留足够的解释。检查融入已有审读与页面检查，升级后重新生成第6版 `reader_value` 记录；同时扩大防御性表达候选的识别范围。审读角色、轮次、内容覆盖要求和已发布案例保持不变。

0.17.0 加入[防御性表达检查](skills/3080-brief/references/defensive-expression.md)，覆盖开头、图中文字、问答表和正文。现有审读会统计确认多余的免责与兜底，保留影响判断的关键限定，并要求当前稿件的第4版上下文审读记录。审读角色、轮次和已发布案例保持不变。

0.16.0 加强[检查后交付的连接](skills/3080-brief/references/host-integration.md)：核对实际证据文件及当前任务后，才返回检查过的内容；并在原有上下文审读中区分写作指令与读者真正需要的信息。应用仍须主动接入，不会因安装 Skill 自动获得全局拦截。新增的判断校准工具统计漏判、误改和遗漏运行，不认证写作质量。详见[版本说明](CHANGELOG.md)。

0.15.0 将[直接表达检查](skills/3080-brief/references/direct-expression.md)接入写前、写中和成稿审阅：比较反复纠偏、提醒与同样准确的直接说法，再检查它们对整篇阅读的累积影响。必要的禁令、拒绝、否定结论和有用的重复仍可保留。已有审阅和交付程序要求提供当前稿件的比较记录，不增加审阅人、轮次或禁用词门槛。新任务需包含 `expression_plan`、段落单元的 `expression_review` 及第 5 版 `reader_value` 记录。

0.14.0 检查文章是否真正完成正文，而不只是生成开头总结。[正文计划](skills/3080-brief/references/reading-layout-contract.md)先根据原文确定读者需要回答的问题，再对应到可见的解释，由已有的读者和来源审阅检查是否充分。空正文、只有标题或藏在不可见区域的答案，不能再按完整文章交付。原文信息少时仍可简写，不设最低字数，也不增加审稿轮次。

[运行记录与交付检查](skills/3080-brief/references/writing-execution.md)保留真实审阅结果，支持有限次数的中断恢复，并确保交付文件就是检查过的版本。完整审阅、局部复核、用户明确指定的 Fast 自检，以及三轮未通过后的草稿，仍有不同的交付状态。这些检查不等于所有客户端都被强制接入，也不能保证语义质量。旧记录需要补齐新版证据；应在写作前建立运行记录，不能事后把成稿标成已按流程完成。

原文忠实性、结论／图／问答表各自的作用、开头必答信息和图表加权覆盖要求不变。写作案例仍按需读取。迁移细节及历史改动见[版本说明](CHANGELOG.md)。

运行完整离线测试：

```bash
bash skills/3080-brief/scripts/self_test.sh
```

单独检查运行上下文和飞书依赖：

```bash
python3 skills/3080-brief/scripts/check_context_budget.py skills/3080-brief --json
python3 skills/3080-brief/scripts/check_dependencies.py --mode feishu --json
```

仓库结构：

```text
skills/3080-brief/   可安装的 Agent Skill
docs/examples/       带源链接的真实案例
docs/assets/         README 和社交预览图
.github/workflows/   离线 CI
```

## 隐私与边界

- 不要在 Issue 或案例中公开文档 token、租户标识、凭据或内部指标。
- 只有真正运行了独立审阅或盲读复述时，才会对外声明其完成。
- 带来源的案例只代表其标注获取日期时可验证的产品行为与证据。
- 本项目不使用 with-skill/without-skill 基准宣传。

贡献方式见 [CONTRIBUTING.md](CONTRIBUTING.md)，安全问题见 [SECURITY.md](SECURITY.md)，许可证为 [MIT](LICENSE)。
