# AI-Teacher

A harness that turns an AI coding agent into a daily teacher. It is a [Claude Code](https://claude.com/claude-code) skill. Your progress lives in plain Markdown notes, so the teacher remembers where you are from one day to the next.

## What it does

```
research the topic → 5-level growth map → one whole section per day
   → visual HTML explainer → you restate it in your own words (Feynman loop)
   → one-page cheat sheet → exam after each level (one question at a time)
   → re-teach only what you missed → tomorrow's plan adapts to your scores
   → each section comes back for review at 1, 2, 4, 7, 15, 30, 90, 180 days
```

- **Growth map.** For a new topic, it estimates the study time (with sources) and builds 5 levels: complete beginner → beginner → competent → advanced → can run a project alone. Each level lists sections, common mistakes, an exercise and pass criteria.
- **Whole-section lessons.** Each lesson covers a full section: the problem, the mechanism, a worked example, then limits and mistakes. It does not teach a few sentences and then quiz you.
- **Visual explainers.** Every section gets a standalone HTML page with diagrams. Text alone is dry.
- **No out-of-scope questions.** Every question is checked against what has actually been taught. If a question uses material that was not taught, it is cancelled: no score, no weak point.
- **Feynman loop.** You restate the idea in your own words, technical terms included. Your answer is judged on content only (✅ correct / ⚠️ missing core points / ❌ wrong). "Explain like I'm 5" applies to the teacher's explanations, not to how you must answer.
- **Examiner.** After each level: 6–10 questions, easy to hard, one per message, each scored out of 10. The teacher re-teaches only the gaps. If you do not pass, it plans remediation and re-tests the failed questions.
- **Forgetting-curve reviews.** Every learned section is reviewed 1, 2, 4, 7, 15, 30, 90 and 180 days after you first learned it (the Ebbinghaus forgetting curve). The intervals, the number of reviews and on/off are configurable.
- **Adaptive daily plan.** Each day = the reviews due today + new material, adjusted for your weak points, the unfinished step, and how fast you went last time.
- **Notes, not transcripts.** It stores structured records (objective, what was taught, each question, a summary of your answer, the score), never raw chat logs.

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

3. Optional: install a visual-explainer skill (for example one named `eli5-plus`). The harness uses it if it is there. Without it, the harness builds the HTML pages itself.

## Use

In Claude Code, from the folder where your notes should live (an Obsidian vault works well):

- `/learning-harness`, or say "today's learning": starts or continues today's session.
- "I want to learn <topic>": onboards a new topic. It asks for your background, daily minutes, goal and deadline.
- "Pause <topic>": sets the topic to `paused`.

By default the notes go into `Learning/` in the current folder. To use another folder, tell the agent, or edit the "Learning root" part of `SKILL.md`.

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

All date arithmetic is done by [`scripts/review_schedule.py`](skills/learning-harness/scripts/review_schedule.py) (Python 3.8+, standard library only), which keeps every planned review in `Review Schedule.md`:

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
    Progress.md              state machine in the frontmatter (phase, level, section, weak points, review queue)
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
  scripts/        review_schedule.py
  templates/      note templates the skill copies (including Learning Config.md)
examples/
  daily-learning-task.md
  review-check-task.md
```

## License

[MIT](LICENSE)
