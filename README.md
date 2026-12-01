# AI-Teacher

**English** · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

A harness that turns an AI coding agent into a daily teacher. It is a [Claude Code](https://claude.com/claude-code) skill. Your progress lives in plain Markdown notes, so the teacher remembers where you are from one day to the next.

## What it does

```
research the topic → 5-level growth map → one whole section per day
   → visual HTML explainer → you restate it in your own words (Feynman loop)
   → one-page cheat sheet → exam after each level (one question at a time)
   → re-teach only what you missed → tomorrow's plan adapts to your scores
   → each section comes back for review at 1, 2, 4, 7, 15, 30, 90, 180 days
```

- **Growth map.** For a new topic, it researches the topic, estimates the study time (with sources) and builds 5 levels: complete beginner → beginner → competent → advanced → can run a project alone. Each level has common mistakes, an exercise and pass criteria.
- **Prerequisite map (DAG).** Sections are linked by real "learn A before B" prerequisites, not forced into one line. You can pick any section that is ready. Each section says how deep to go (Recognize → Understand → Use → Transfer → DeepMastery), what you will be able to do ("Can …" objectives) and how that is checked (observable evidence).
- **Whole-section lessons.** Each lesson covers a full section: the problem, the mechanism, a worked example, then limits and mistakes. It does not teach a few sentences and then quiz you.
- **Visual explainers.** Every section gets a standalone HTML page with diagrams. Text alone is dry.
- **No out-of-scope questions.** Every question is checked against what has actually been taught. If a question uses material that was not taught, it is cancelled: no score, no weak point.
- **Feynman loop.** You restate the idea in your own words, technical terms included. Your answer is judged on content only (✅ correct / ⚠️ missing core points / ❌ wrong). "Explain like I'm 5" applies to the teacher's explanations, not to how you must answer.
- **Examiner.** After each level: 6–10 questions, easy to hard, one per message, each scored out of 10. The teacher re-teaches only the gaps. If you do not pass, it plans remediation and re-tests the failed questions.
- **Forgetting-curve reviews.** Every learned section is reviewed 1, 2, 4, 7, 15, 30, 90 and 180 days after you first learned it (the Ebbinghaus forgetting curve). The intervals, the number of reviews and on/off are configurable.
- **Progress dashboard.** Each topic's `Progress.md` shows progress bars (overall and per level) and a weekly study heat map.
- **Adaptive daily plan.** Each day = the reviews due today + new material, adjusted for your weak points, the unfinished step, and how fast you went last time.
- **Notes, not transcripts.** It stores structured records (objective, what was taught, each question, a summary of your answer, the score), never raw chat logs.

## Recommended setup

The harness works with any folder of Markdown notes, but it is designed for this setup:

| | Why | Required? |
|---|---|---|
| [Claude Code](https://claude.com/claude-code) | Runs the skill and the scheduled daily session. | Yes |
| Python 3.8+ | Runs the review scheduler and the dashboard script (standard library only). | Yes |
| [ELI5+ skill](https://github.com/qqyumidi/eli5-plus) (`eli5-plus`, MIT) | Builds better visual explainer pages: diagrams, analogies with their limits, meaningful animation. Without it, the harness builds simpler pages itself. | Recommended |
| [Obsidian](https://obsidian.md) | Use the notes folder as a vault: wikilinks, callouts, the dashboard and the explainer pages all render there. | Recommended |

Useful Obsidian community plugins (none is required):

- **Obsidian Git**: backs up the notes to a git repository automatically.
- **Dataview**: queries across topics, for example all weak points or all exams.
- **Calendar**: opens a day's session note from a calendar.
- **Heatmap Calendar**: an interactive heat map, if you want one in addition to the static one in `Progress.md`.
- **Templater**: if you also want to create notes from the templates by hand.

## Install

1. Get the repository:

   ```bash
   git clone https://github.com/Mike0Wayne/AI-Teacher.git
   ```

2. Copy the skill (with its `scripts/` and `templates/` folders) into your Claude Code skills folder:

   ```bash
   cp -r AI-Teacher/skills/learning-harness ~/.claude/skills/
   ```

   To use it in one project only, copy it to `<project>/.claude/skills/` instead.

3. Recommended: install the [ELI5+](https://github.com/qqyumidi/eli5-plus) skill the same way, and open your notes folder in Obsidian (see above):

   ```bash
   git clone https://github.com/qqyumidi/eli5-plus.git
   ```

   ```bash
   cp -r eli5-plus/skills/eli5-plus ~/.claude/skills/
   ```

## Use

In Claude Code, from the folder where your notes should live (an Obsidian vault works well):

- `/learning-harness`, or say "today's learning": starts or continues today's session.
- "I want to learn <topic>": onboards a new topic. It asks for your background, daily minutes, goal and deadline.
- "Pause <topic>": sets the topic to `paused`.

By default the notes go into `Learning/` in the current folder. To use another folder, tell the agent, or edit the "Learning root" part of `SKILL.md`.

## Growth map and prerequisites

Each section of `Growth Map.md` is a block like this:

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

- **Needs** form a directed acyclic graph. A section can only need sections of the same or an earlier level, so each level still ends with an exam.
- **Objectives** drive the lesson, **evidence** drives the exercise, the Feynman judging and the exam. A section counts as done only when your own work meets its evidence; a generated lesson is never proof.
- How to write a good map: [`references/map-quality.md`](skills/learning-harness/references/map-quality.md). How to research a topic: [`references/research.md`](skills/learning-harness/references/research.md).
- Older maps with plain `- S1 title` lines still work; their sections are treated as a straight line.

[`scripts/growth_map.py`](skills/learning-harness/scripts/growth_map.py) checks and uses the map:

```bash
python growth_map.py check    <root> <Topic>          # validate: fields, vague verbs, needs, cycles
python growth_map.py ready    <root> <Topic>          # sections whose prerequisites are done
python growth_map.py complete <root> <Topic> L1-S2    # mark done after the evidence is met
python growth_map.py show     <root> <Topic> L1-S2    # one section's fields
python growth_map.py mermaid  <root> <Topic>          # the map as a Mermaid diagram
```

The depth scale, the "Can …" objective rule and the evidence rule are adapted from the skill-tree generator in [MapFlow](https://github.com/rongyan-123/MapFlow) (MIT).

## Progress dashboard

At the end of each session the teacher runs [`scripts/progress_report.py`](skills/learning-harness/scripts/progress_report.py). It writes a block into the topic's `Progress.md`, between `<!-- progress:start -->` and `<!-- progress:end -->`. Everything outside that block is left alone.

```
python progress_report.py <root> <Topic>            # update Progress.md
python progress_report.py <root> <Topic> --print    # preview only
```

Example:

> **Overall** `████████░░░░░░░░░░░░` **40%** (6/15 sections) · now: L3 S1 · phase `learn`
>
> | Level | Sections | | Status |
> |---|---|---|---|
> | L1 | `██████████` | 3/3 | ✅ passed (exam avg 7.17) |
> | L2 | `██████████` | 3/3 | ✅ passed (exam avg 8.67) |
> | L3 | `░░░░░░░░░░` | 0/3 | 📖 learning |
>
> study days: **7** · current streak: **2** d · reviews done: **12/48** · next review: **2026-11-17**
>
> | | 11/2 | 11/9 | 11/16 |
> |---|:-:|:-:|:-:|
> | Mon | ⬜ | 🟧 | 🟥 |
> | Tue | ⬜ | 🟧 |   |
> | Wed | ⬜ | 🟨 |   |
> | Thu | ⬜ | 🟧 |   |
> | Fri | ⬜ | 🟥 |   |
> | Sat | ⬜ | ⬜ |   |
> | Sun | ⬜ | 🟨 |   |
>
> ⬜ none · 🟨 light · 🟧 medium · 🟥 heavy

- Progress counts completed sections (the `completed` list) and, when every section has `Minutes:`, study time against the plan. The dashboard also lists the sections that are ready and draws the whole map as a Mermaid diagram (done / current / ready / locked), which Obsidian and GitHub render.
- The heat map has one column per week (Monday first). A day's value is the `minutes:` field of its session note. If no session note records minutes, it is the number of recorded entries plus one per review done.
- Plain Markdown (Unicode bars, emoji squares): no plugin needed, and it renders on GitHub too.

## Review schedule

Reviews are on by default. Settings live in the frontmatter of `Learning Config.md` in your notes folder (created on the first run from [`templates/Learning Config.md`](skills/learning-harness/templates/Learning%20Config.md)):

```yaml
review_enabled: true                                     # false = no scheduled reviews
review_intervals: [1d, 2d, 4d, 7d, 15d, 30d, 90d, 180d]  # offsets from the FIRST learning session
review_max: all                                          # all | a number | forever
review_then_every: 180d                                  # gap after the last interval
```

- **Intervals** use the units `w d h m s`, combined freely: `30s`, `20m`, `10h`, `1d 10h 20m 30s`. Each one counts from the first time you learned the section, not from the previous review.
- Day-only offsets are due on that calendar day. Offsets with hours, minutes or seconds are due at that exact time.
- **Number of reviews**: `all` = one per interval. A smaller number uses the first N intervals. A larger number (or `forever`) keeps adding reviews every `review_then_every`.
- If you miss reviews, the item is reviewed once and the older reviews are marked skipped. A bad review score adds a weak point; the plan itself does not shift.

All date arithmetic is done by [`scripts/review_schedule.py`](skills/learning-harness/scripts/review_schedule.py), which keeps every planned review in `Review Schedule.md`:

```bash
python review_schedule.py add  <root> "Topic L1-S2" Topic --learned "2026-01-05 10:00"
python review_schedule.py due  <root>                 # exit 0 = something due, 2 = nothing due
python review_schedule.py done <root> "Topic L1-S2" --score 8
python review_schedule.py next <root>                 # next due time
python review_schedule.py list <root>
```

### Automated schedule

- [`examples/daily-learning-task.md`](examples/daily-learning-task.md): one run per day, due reviews first and then new material. Use it as a Claude Code desktop scheduled task, or call it with `claude -p` from cron or Windows Task Scheduler. With day-based intervals this is all you need.
- [`examples/review-check-task.md`](examples/review-check-task.md): only for intervals shorter than a day. Run it as often as your shortest interval needs, for example hourly. It ends silently when nothing is due. Intervals shorter than that (such as `30s`) are handled while you are in a session.

## Note layout

```
Learning/
  Learning Index.md          all topics, the active topic, next step
  Learner Profile.md         your durable patterns: background, what works, repeated mistakes, preferences
  Learning Config.md         review schedule settings
  Review Schedule.md         every planned review (written by the script)
  Topics/<Topic>/
    Progress.md              state machine in the frontmatter + progress dashboard
    Growth Map.md
    Sessions/YYYY-MM-DD.md
    Explainers/Lx-Sy <Name>.html
    Cheat Sheets/Lx-Sy <Section>.md
    Exams/Lx Exam.md
```

The notes use YAML frontmatter, `[[wikilinks]]` and Obsidian callouts. They are still readable in any Markdown viewer.

## Language

The teacher teaches and writes notes in the language you write in. The templates are in English. You can translate the headings; keep them the same in every note.

## Repository

```
skills/learning-harness/
  SKILL.md        the full rule set
  references/     map-quality.md, research.md
  scripts/        growth_map.py, review_schedule.py, progress_report.py
  templates/      note templates the skill copies (including Learning Config.md)
examples/
  daily-learning-task.md
  review-check-task.md
```

Mirror: [gitcode.com/l1nx/AI_Teacher](https://gitcode.com/l1nx/AI_Teacher)

## License

[MIT](LICENSE)
