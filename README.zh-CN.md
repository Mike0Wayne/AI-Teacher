# AI-Teacher

[English](README.md) · **简体中文** · [日本語](README.ja.md)

把 AI 编程助手变成每日老师的一套 harness。它是一个 [Claude Code](https://claude.com/claude-code) 技能（skill）。学习进度保存在普通的 Markdown 笔记里，所以老师每天都记得你学到了哪里。

## 它做什么

```
研究主题 → 5 级成长地图 → 每天至少讲完一整节
   → 可视化 HTML 解释页 → 你用自己的话复述（费曼法）
   → 每节一页速查 → 每级结束考核（一次只问一题）
   → 只补讲没掌握的部分 → 第二天的计划根据得分调整
   → 每节在第 1、2、4、7、15、30、90、180 天回来复习
```

- **成长地图**：新主题先做研究、估算学习时长（附来源），再建 5 个等级：完全新手 → 入门 → 熟练 → 进阶 → 能独立做项目。每级有常见错误、练习和晋级标准。
- **前置依赖图（DAG）**：各节之间按真实的“先学 A 再学 B”连接，不强行排成一条线；前置都完成的节都可以选。每节写明学到多深（Recognize → Understand → Use → Transfer → DeepMastery）、学完能做什么（以“Can …/能……”开头的目标）以及怎么验收（可观察的证据）。
- **一次讲完一整节**：每次讲解覆盖完整一节：要解决的问题、机制、例题、限制和常见错误。不会讲几句就停下来提问。
- **可视化解释页**：每节生成一个独立的 HTML 图解页。纯文字太干。
- **不超纲**：每道题都先核对是否已经讲过。用到没讲过的内容的题目作废：不计分，不记薄弱点。
- **费曼法**：你用自己的话复述，可以用专业术语。只评内容（✅ 正确 / ⚠️ 漏掉的核心点 / ❌ 错误）。“讲给 5 岁小孩听”是对老师讲解的要求，不是对你回答方式的要求。
- **考官**：每级结束 6–10 题，由易到难，一次一题，每题 10 分制。只补讲没掌握的部分；未通过则安排补救并重考错题。
- **遗忘曲线复习**：每节在第一次学习后第 1、2、4、7、15、30、90、180 天复习（艾宾浩斯遗忘曲线）。间隔、次数、开关都可以配置。
- **进度仪表盘**：每个主题的 `Progress.md` 里有进度条（总体 + 每级）和按周排列的学习热力图。
- **自适应每日计划**：每天 = 今日到期复习 + 新内容，并按薄弱点、未完成步骤和上次的速度调整。
- **只存笔记，不存聊天记录**：保存结构化记录（目标、讲了什么、每道题、回答摘要、得分），不保存原始对话。

## 推荐环境

任何 Markdown 笔记文件夹都能用，但按下面的环境设计：

| | 用途 | 是否必需 |
|---|---|---|
| [Claude Code](https://claude.com/claude-code) | 运行技能和每日定时学习。 | 必需 |
| Python 3.8+ | 运行复习计划脚本和仪表盘脚本（只用标准库）。 | 必需 |
| [ELI5+ 技能](https://github.com/qqyumidi/eli5-plus)（`eli5-plus`，MIT） | 生成更好的可视化解释页：图解、标明边界的类比、有意义的动画。没有它时，harness 自己生成较简单的页面。 | 推荐 |
| [Obsidian](https://obsidian.md) | 把笔记文件夹当作 vault 打开：双链、callout、仪表盘和解释页都能正常显示。 | 推荐 |

有用的 Obsidian 社区插件（都不是必需的）：

- **Obsidian Git**：自动把笔记备份到 git 仓库。
- **Dataview**：跨主题查询，例如所有薄弱点、所有考核。
- **Calendar**：从日历打开某天的学习记录。
- **Heatmap Calendar**：如果想在 `Progress.md` 的静态热力图之外再要一个可交互的热力图。
- **Templater**：如果你也想手动用模板建笔记。

## 安装

1. 获取仓库：

   ```bash
   git clone https://github.com/Mike0Wayne/AI-Teacher.git
   ```

   国内可以用镜像：`https://gitcode.com/l1nx/AI_Teacher.git`

2. 把技能（连同 `scripts/` 和 `templates/` 文件夹）复制到 Claude Code 的技能目录：

   ```bash
   cp -r AI-Teacher/skills/learning-harness ~/.claude/skills/
   ```

   只想在某个项目里用，就复制到 `<项目>/.claude/skills/`。

3. 推荐：用同样方式安装 [ELI5+](https://github.com/qqyumidi/eli5-plus) 技能，并用 Obsidian 打开笔记文件夹（见上）：

   ```bash
   git clone https://github.com/qqyumidi/eli5-plus.git
   ```

   ```bash
   cp -r eli5-plus/skills/eli5-plus ~/.claude/skills/
   ```

## 使用

在 Claude Code 里，从存放笔记的文件夹（Obsidian vault 最合适）：

- `/learning-harness`，或说“今日学习”：开始或继续今天的学习。
- “我要学 <主题>”：建立新主题。会问你的背景、每天时间、目标和截止日期。
- “暂停 <主题>”：把主题状态设为 `paused`。

笔记默认放在当前文件夹下的 `Learning/`。要换位置，直接告诉 AI，或修改 `SKILL.md` 里的 “Learning root” 部分。

老师用你说话的语言讲课和写笔记。模板是英文的；标题可以翻译，但每篇笔记要保持一致。

## 成长地图与前置依赖

`Growth Map.md` 里每一节是这样一个块：

```markdown
### L2-S1 Merge conflicts
- Depth: Use — conflicts happen in every team and must be resolved without help
- Needs: L1-S2, L1-S3
- Minutes: 50
- Key concepts: conflict markers, merge base, resolution
- Objectives:
  - Can resolve a two-way conflict and finish the merge
  - Can explain where each side of the conflict markers comes from
- Evidence:
  - Resolves a prepared conflict; `git log --graph` shows the merge commit
  - Explains the three parts of a conflict block on a real example
```

- **Needs（前置）**构成有向无环图。一节只能依赖同级或更早等级的节，所以每级仍以考核结束。
- **Objectives（目标）**决定讲什么，**Evidence（证据）**决定练习、费曼评判和考核。只有你自己的作答满足证据，这一节才算完成；AI 生成的讲解永远不算证明。
- 怎么写好地图：[`references/map-quality.md`](skills/learning-harness/references/map-quality.md)。怎么研究主题：[`references/research.md`](skills/learning-harness/references/research.md)。字段名也可以写成中文（深度 / 前置 / 分钟 / 关键概念 / 目标 / 验收证据）。
- 只有 `- S1 标题` 行的旧地图仍然可用，各节按一条直线处理。

[`scripts/growth_map.py`](skills/learning-harness/scripts/growth_map.py) 负责检查和使用地图：

```bash
python growth_map.py check    <root> <Topic>          # validate: fields, vague verbs, needs, cycles
python growth_map.py ready    <root> <Topic>          # sections whose prerequisites are done
python growth_map.py complete <root> <Topic> L1-S2    # mark done after the evidence is met
python growth_map.py show     <root> <Topic> L1-S2    # one section's fields
python growth_map.py mermaid  <root> <Topic>          # the map as a Mermaid diagram
```

深度分级、“能……”目标写法和证据规则改编自 [MapFlow](https://github.com/rongyan-123/MapFlow) 的技能树生成器（MIT）。

## 进度仪表盘

每次学习结束时，老师运行 [`scripts/progress_report.py`](skills/learning-harness/scripts/progress_report.py)，把一段内容写进该主题的 `Progress.md`，位置在 `<!-- progress:start -->` 和 `<!-- progress:end -->` 之间。这段以外的内容不会被改动。

```
python progress_report.py <root> <Topic>            # 更新 Progress.md
python progress_report.py <root> <Topic> --print    # 只预览
```

示例：

> **Overall** `████████░░░░░░░░░░░░` **40%** (6/15 sections) · now: L3 S1 · phase `learn`
>
> | Level | Sections | | Status |
> |---|---|---|---|
> | L1 | `██████████` | 3/3 | ✅ passed (exam avg 7.17) |
> | L2 | `██████████` | 3/3 | ✅ passed (exam avg 8.67) |
> | L3 | `░░░░░░░░░░` | 0/3 | 📖 learning |
>
> | | 11/2 | 11/9 | 11/16 |
> |---|:-:|:-:|:-:|
> | Mon | ⬜ | 🟧 | 🟥 |
> | Tue | ⬜ | 🟧 |   |
> | Wed | ⬜ | 🟨 |   |
>
> ⬜ none · 🟨 light · 🟧 medium · 🟥 heavy

- 进度按已完成的节（`completed` 列表）计算；如果每节都写了 `Minutes:`，还会显示学习时间与计划的对比。仪表盘还会列出当前可学的节，并用 Mermaid 画出整张地图（已完成 / 当前 / 可学 / 未解锁），Obsidian 和 GitHub 都能显示。
- 热力图每列一周（周一开始）。每天的值取学习记录 frontmatter 里的 `minutes:`；如果没有任何记录写了分钟数，就用当天的记录条数，每完成一次复习再加 1。
- 纯 Markdown（Unicode 进度条、emoji 方块）：不需要插件，在 GitHub 上也能显示。

## 复习计划

复习默认开启。设置在笔记文件夹里 `Learning Config.md` 的 frontmatter 中（第一次运行时从 [`templates/Learning Config.md`](skills/learning-harness/templates/Learning%20Config.md) 生成）：

```yaml
review_enabled: true                                     # false = 关闭定时复习
review_intervals: [1d, 2d, 4d, 7d, 15d, 30d, 90d, 180d]  # 从“第一次学习”算起
review_max: all                                          # all | 数字 | forever
review_then_every: 180d                                  # 列表用完后的间隔
```

- **间隔**单位 `w d h m s`，可自由组合：`30s`、`20m`、`10h`、`1d 10h 20m 30s`。每个间隔都从第一次学习该节算起，不是从上一次复习算起。
- 只含天的间隔在那一天到期；含小时、分钟或秒的间隔在精确时刻到期。
- **复习次数**：`all` = 每个间隔一次；比列表少就只用前 N 个；更大（或 `forever`）就每隔 `review_then_every` 继续加。
- 漏掉的复习只补一次，更早的标记为 skipped。复习得分低会记为薄弱点，但计划本身不变。

所有日期计算都由 [`scripts/review_schedule.py`](skills/learning-harness/scripts/review_schedule.py) 完成，计划保存在 `Review Schedule.md`：

```bash
python review_schedule.py add  <root> "Topic L1-S2" Topic --learned "2026-01-05 10:00"
python review_schedule.py due  <root>                 # 退出码 0 = 有到期，2 = 没有
python review_schedule.py done <root> "Topic L1-S2" --score 8
python review_schedule.py next <root>                 # 下一次到期时间
python review_schedule.py list <root>
```

### 自动调度

- [`examples/daily-learning-task.md`](examples/daily-learning-task.md)：每天一次，先做到期复习，再学新内容。可作为 Claude Code 桌面端定时任务，或用 cron / Windows 任务计划程序调用 `claude -p`。间隔都以天为单位时，只需要这个。
- [`examples/review-check-task.md`](examples/review-check-task.md)：只在有小于一天的间隔时需要。按最短间隔的需要运行，例如每小时一次；没有到期就安静结束。比这更短的间隔（如 `30s`）在学习会话进行中处理。

## 笔记结构

```
Learning/
  Learning Index.md          所有主题、当前主题、下一步
  Learner Profile.md         长期规律：背景、有效方法、反复出错、偏好
  Learning Config.md         复习计划设置
  Review Schedule.md         所有已排的复习（由脚本写入）
  Topics/<Topic>/
    Progress.md              frontmatter 状态机 + 进度仪表盘
    Growth Map.md
    Sessions/YYYY-MM-DD.md
    Explainers/Lx-Sy <Name>.html
    Cheat Sheets/Lx-Sy <Section>.md
    Exams/Lx Exam.md
```

笔记使用 YAML frontmatter、`[[双链]]` 和 Obsidian callout；在其他 Markdown 阅读器里也能读。

## 仓库结构

```
skills/learning-harness/
  SKILL.md        完整规则
  references/     map-quality.md、research.md
  scripts/        growth_map.py、review_schedule.py、progress_report.py
  templates/      技能复制使用的笔记模板（含 Learning Config.md）
examples/
  daily-learning-task.md
  review-check-task.md
```

`SKILL.md` 是英文的；AI 会按你的语言教学。如果本文与英文 README 不一致，以英文版为准。

## 许可证

[MIT](LICENSE)
