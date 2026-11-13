# AI-Teacher

A harness that turns an AI coding agent into a daily teacher. It is a [Claude Code](https://claude.com/claude-code) skill. Your progress lives in plain Markdown notes, so the teacher remembers where you are from one day to the next.

## What it does

```
research the topic → 5-level growth map → one whole section per day
   → visual HTML explainer → you restate it in your own words (Feynman loop)
   → one-page cheat sheet → exam after each level (one question at a time)
   → re-teach only what you missed → tomorrow's plan adapts to your scores
```

- **Growth map.** For a new topic, it estimates the study time (with sources) and builds 5 levels: complete beginner → beginner → competent → advanced → can run a project alone. Each level lists sections, common mistakes, an exercise and pass criteria.
- **Whole-section lessons.** Each lesson covers a full section: the problem, the mechanism, a worked example, then limits and mistakes. It does not teach a few sentences and then quiz you.
- **Visual explainers.** Every section gets a standalone HTML page with diagrams. Text alone is dry.
- **No out-of-scope questions.** Every question is checked against what has actually been taught. If a question uses material that was not taught, it is cancelled: no score, no weak point.
- **Feynman loop.** You restate the idea in your own words, technical terms included. Your answer is judged on content only (✅ correct / ⚠️ missing core points / ❌ wrong). "Explain like I'm 5" applies to the teacher's explanations, not to how you must answer.
- **Examiner.** After each level: 6–10 questions, easy to hard, one per message, each scored out of 10. The teacher re-teaches only the gaps. If you do not pass, it plans remediation and re-tests the failed questions.
- **Adaptive daily plan.** Each day starts from your notes: weak points, spaced review (1 / 3 / 7 / 14 days), the unfinished step, and how fast you went last time.
- **Notes, not transcripts.** It stores structured records (objective, what was taught, each question, a summary of your answer, the score), never raw chat logs.

## Install

1. Get the repository:

   ```bash
   git clone https://github.com/Mike0Wayne/AI-Teacher.git
   ```

2. Copy the skill into your Claude Code skills folder:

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

### Daily schedule (optional)

[`examples/daily-learning-task.md`](examples/daily-learning-task.md) is a prompt for a daily scheduled run. Use it as a Claude Code desktop scheduled task, or call it with `claude -p` from cron or Windows Task Scheduler.

## Note layout

```
Learning/
  Learning Index.md          all topics, the active topic, next step
  Learner Profile.md         your durable patterns: background, what works, repeated mistakes, preferences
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
  templates/      note templates the skill copies
examples/
  daily-learning-task.md
```

## License

[MIT](LICENSE)
