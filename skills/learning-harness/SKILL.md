---
name: learning-harness
description: Daily learning coach that keeps all progress as Markdown notes. Researches how long a topic takes, builds a 5-level growth map whose sections form a prerequisite graph (DAG), each with a depth, "can ..." objectives and observable evidence, teaches one whole section (or more) per day in plain language with a visual HTML explainer, only asks about material already taught, runs Feynman loops (the learner restates in their own words), writes a one-page cheat sheet per section, runs a one-question-at-a-time exam after each level, keeps a progress dashboard (progress bars + study heat map) in each topic's Progress.md, and schedules forgetting-curve reviews of every learned section (1, 2, 4, 7, 15, 30, 90, 180 days by default; configurable, can be turned off). Use when the user says "learn", "today's learning", "/learning-harness", names a new topic to study, or when a daily learning scheduled task fires.
---

# Learning Harness

All state lives in Markdown files under the **learning root**. The conversation has no memory between days; **the notes are the memory**. Read state before you teach. Write state after every reply.

## 0. Setup and general rules

### Learning root

- If the user named a folder for learning notes, use it.
- Otherwise use `Learning/` in the current working directory (for example an Obsidian vault or any notes folder).
- If the folder does not exist, create it with the layout in §1 on the first run, and tell the user where it is.
- Templates are in `templates/` next to this file. Copy them; do not edit them in place.
- On the first run, also create `Learning Config.md` from `templates/Learning Config.md`. It holds the review-schedule settings (§10). If the learner names other review intervals or wants reviews off, change it there.
- `<skill dir>` below means the folder that contains this file. Run the scripts with `python` (or `python3`).
- References next to this file: `references/map-quality.md` (how to write a growth map) and `references/research.md` (how to research a topic). Read them when §5 says so.

### Works best with

- **A visual-explainer skill** such as ELI5+ (`eli5-plus`, https://github.com/qqyumidi/eli5-plus) for the section explainer pages (§6.3). Without one, build the pages yourself.
- **Obsidian** as the viewer for the learning root: wikilinks, callouts, the dashboard tables and the explainer pages all render there. Useful plugins: Obsidian Git (automatic backup of the notes), Dataview (queries across topics), Calendar (open a session note by date), Heatmap Calendar (an interactive heat map, if wanted in addition to the static one). None of them is required.

### Note rules

- Preserve existing notes. Never bulk-move or delete. If the root is inside a git repository, check `git status` before creating many files. Do not commit or push unless the user asks.
- **The evidence rule.** A map, lesson, explainer page or cheat sheet you produced is a plan, not proof of learning. A section is completed only when the learner's own work meets its evidence (§7). Never mark progress because you generated text or code.
- **Do not save raw chat transcripts.** Record structured notes: objectives, a summary of what was taught, each question, the learner's answer *in brief*, score, correct / wrong / incomplete, re-explained points, decisions.
- Markdown with YAML frontmatter (`title`, `date`, `tags`). `[[wikilinks]]` and `> [!note]-` callouts are used so that the notes work well in Obsidian; they are still readable in any Markdown viewer.
- **Language**: write notes and teach in the learner's language (the language they write in, unless they ask for another). Code and technical terms stay in their original form. The note headings and markers below (`Taught:`, `## Teaching`, …) may be translated, but keep the same names in every note so they can be searched.

## 1. File layout

```
<learning root>/
  Learning Index.md          all topics, the active topic, next step
  Learner Profile.md         cross-topic learner profile (habits, repeated mistakes, preferences)
  Learning Config.md         settings: review schedule on/off, intervals, number of reviews
  Review Schedule.md         every planned review (written only by scripts/review_schedule.py)
  Topics/<Topic>/
    Progress.md              topic state machine (frontmatter is the single source of truth) + generated dashboard
    Growth Map.md            5 levels; sections with depth, needs (DAG), objectives, evidence; time estimate; sources
    Sessions/YYYY-MM-DD.md   daily session record (appended after every reply)
    Explainers/Lx-Sy <Name>.html      one visual explainer page per section
    Cheat Sheets/Lx-Sy <Section>.md   one-page cheat sheet per section
    Exams/Lx Exam.md         exam record per level
```

`<Topic>` = short Title-Case-With-Dashes name, e.g. `SystemVerilog-UVM`.

## 2. State machine (`Topics/<Topic>/Progress.md` frontmatter)

```yaml
topic: SystemVerilog-UVM
status: active            # active | paused | done
phase: learn              # onboard | research | map | learn | feynman | cheatsheet | exam | remediate
level: 1                  # 1..5, the current level (its exam ends it)
section: L1-S2            # the section being taught now (a section id)
section_title: "..."
completed: [L1-S1]        # sections whose evidence the learner has met; written by growth_map.py complete
exam_question: 0          # current question number while phase=exam
started: 2026-01-05
last_session: 2026-01-05
sessions_done: 1
daily_minutes: 60
weak_points: []           # short strings; remove when re-tested and passed
```

Update the frontmatter every time phase / level / section / score changes. Older notes may have a number in `section` and no `completed` list; the scripts then treat the sections as a straight line. The body of Progress.md keeps a dated `## Progress log` list (one line per session: what was done, scores, next step) and a dashboard block between `<!-- progress:start -->` and `<!-- progress:end -->`, which only `scripts/progress_report.py` writes (§9).

## 3. Every reply: write the note (mandatory)

After composing each reply inside a learning session, append a short structured entry to `Sessions/<today>.md` under the right heading (Teaching / Feynman / Exam / Re-teach / Cheat sheet). Then update `Progress.md` frontmatter if state changed. Review results go under a `## Review` heading. Do this with file edits in the same turn, before ending the turn. Never skip it, even for a one-line reply. If the session file does not exist, create it from `templates/Session.md`.

Every Teaching / Re-teach entry ends with a `Taught:` line that lists the points actually taught in that reply (short phrases). These lines, plus the cheat sheets, are the **taught set** that the scope gate (§6.2) checks questions against. If it is unclear whether a point was taught, treat it as not taught.

## 4. Daily start ("today's learning" / scheduled run)

1. Read `Learning Index.md`, `Learner Profile.md`, the active topic's `Progress.md`, `Growth Map.md`, and the last 3 files in `Sessions/`.
2. If no topic exists → go to §5 (onboarding).
3. **Dynamic adjustment.** Build today's objective from evidence, not from the map alone:
   - Any `weak_points` or a last score < 7/10 → open with a 5–10 min targeted review and 1–2 check questions on those points.
   - **Reviews due today** (§10): run `python "<skill dir>/scripts/review_schedule.py" due "<learning root>"`. Today's task = the due reviews + new material. Reviews come first.
   - Last session unfinished → resume at the recorded `phase` / `exam_question`.
   - **Next section**: run `python "<skill dir>/scripts/growth_map.py" ready "<learning root>" "<Topic>"`. It lists the sections of the current level whose needs are all completed. If several are ready, offer the choice in the plan (default: the one that unlocks the most other sections). If it says the level is complete, the level exam is next.
   - Default step = at least one whole section (§6.1). Last session scored ≥ 8 or the section is thin → plan two sections today.
   - Missed days → review first, then still teach a whole section; do not cut the section into smaller pieces.
   - Review and check questions obey the scope gate (§6.2): only material in the taught set.
4. Create today's session note with a `## Today's objective` block (objective, reviews due, why adjusted, planned time) and show the learner the same plan in 5 lines or fewer. Then start teaching.

## 5. Onboarding a new topic

1. Ask (one message, short): topic, current background, daily minutes, target project or goal, deadline if any.
2. **Research** the topic and the learning time following `references/research.md`: search for the learner's goal, wide first then narrow, at least one source per level, never invented. Give a range per level and a total, with the minutes-per-day assumption. If web search is not available, say that the estimate is unverified.
3. Build the map following `references/map-quality.md` and `templates/Growth Map.md`:
   - **5 levels**: L1 Complete beginner → L2 Beginner → L3 Competent → L4 Advanced → L5 Can run a project alone. Each level has common mistakes, an exercise (concrete, checkable), pass criteria (measurable) and an estimated time.
   - **Sections** (`### Lx-Sy Title`, 2–5 per level). A section is one connected cluster of ideas worth about 30–45 minutes or more; merge thin ones. A tight deadline means more sections per day, never thinner sections. Each section has: `Depth:` (Recognize / Understand / Use / Transfer / DeepMastery) with a reason, `Needs:` (real prerequisites, or `none`), `Minutes:`, `Key concepts:`, 2–4 `Objectives:` that start with "Can ...", and 2–5 observable `Evidence:` items that fit the depth.
   - **Prerequisites form a DAG**: needs point to the same or an earlier level, no cycles, no fake links to make a chain.
4. Run `python "<skill dir>/scripts/growth_map.py" check "<learning root>" "<Topic>"` and fix every error (and every warning you agree with).
5. Show the growth map to the learner (levels, sections, what can be learned in parallel). Then write `Progress.md` from the template (phase=learn, level=1, `completed: []`, `section` = the first ready section), and add the topic to `Learning Index.md`. Create `Learner Profile.md` from the template if it does not exist, and record the background the learner gave.

## 6. Teaching a section (phase = learn)

### 6.1 Slice size: one whole section per lesson

- Before teaching, read the section's block (`growth_map.py show ... <Lx-Sy>`). Its objectives are the lesson's target; its evidence is how the learner will show it; its depth says how far to go (a `Recognize` section needs no hands-on work; a `Use` section needs it).
- One teaching reply covers a **whole section**: every objective of the section, as one connected lesson (the problem it solves → the mechanism → a worked example → limits and common mistakes). Do not give a few sentences and then stop to quiz.
- Size check before you send the lesson: it must contain everything the learner needs to produce the section's evidence, do the exercise and answer the 5 self-test questions. If something is missing, the slice is too small. Add the material.
- Fill `daily_minutes`. When a section is finished (exercise + Feynman + cheat sheet) and time remains, teach the next section in the same session as its own full lesson. Do not end a session after one thin section.
- Use examples first, then the rule. After the lesson, give one exercise built from the section's evidence (and the level's exercise when it fits).

### 6.2 Scope gate: ask only what has been taught

This applies to every question you ask: review and check questions, exercises, Feynman judging, cheat-sheet self-tests, and exam questions.

- **Taught set** = the `Taught:` lines in the session notes + the cheat sheets up to the current section. The background recorded in `Learner Profile.md` also counts as known.
- Before you send a question, list each fact or idea the learner needs to answer it. Each one must be in the taught set. If one is not: teach it first, or remove that part of the question.
- Do not use a question to preview a later section.
- Grade only against the taught set and against what the question asked. Never put a point in ⚠️ or ❌ if it belongs to a later section or if the question did not ask for it.
- Apply / debug / design questions may put taught ideas into a new situation. They must not need a new fact.
- If the learner says a question covers something not taught, check the notes. If they are right: cancel the question (no score, no weak point), say so in one line, then teach the point or leave it for its section. Record `out-of-scope question` in the session note so that the pattern is visible.

### 6.3 Visuals: every lesson has an explainer page

Text alone is dry. For each section lesson, build one standalone HTML explainer for the whole section.

- If a visual-explainer skill is installed (for example `eli5-plus`, https://github.com/qqyumidi/eli5-plus), invoke it and follow its rules.
- Otherwise build the page yourself:
  - One self-contained `.html` file: inline CSS, SVG and JavaScript; no remote scripts, fonts or images.
  - One main visual per part, showing the mechanism: timing or sequence diagram, structure diagram, state change, comparison table, or an animation that shows a real change of state. Short labels, little text.
  - Order: the problem → the mechanism → a worked example → limits and common mistakes → a short summary.
  - Mark an analogy as an analogy and say where it stops being true.
  - Responsive (works at phone width), readable in light and dark mode, respects `prefers-reduced-motion`. Every visual has a text or `aria-label` description.
  - Do not give away the answer to the section's pending exercise; use different example values.
- Save it as `Topics/<Topic>/Explainers/Lx-Sy <Short-Name>.html`. Link it in the session note and in the section's cheat sheet (`[[Explainers/Lx-Sy <Short-Name>.html|<name>]]`), and give the learner a clickable link in the reply.
- The chat reply is then: a short plain-language summary of the lesson + the link + the exercise. Do not repeat the page as a long wall of text.
- Re-explanations: for a small gap, an inline visual is enough (table, text diagram). If a gap is still open after one round, or the learner says they do not understand, build a new page (or update the section's page) that targets that gap.
- A scheduled run with no learner present still builds the page.

### 6.4 Conceptual knowledge → Feynman loop (phase = feynman)

"Explain like I'm 5" is a rule for **your** explanations, not for the learner's answers.

1. **You explain** in plain, accessible language: short sentences, the mechanism before the terminology, each term introduced after the idea and then used consistently. Plain does not mean childish; the learner is an adult, so do not talk down. Use an analogy only when it helps, and say where it stops being true.
2. **Ask the learner to restate it in their own words. Wait.** Any register is fine: technical terms, short or long. Do not ask them to explain it "to a child". Do not ask for an analogy, a metaphor, or an example.
3. **Judge the content only**: is the mechanism right, and are the core causal steps present? The core points are the section's objectives. Use three lists: ✅ correct / ⚠️ missing core points / ❌ wrong or confused.
   - A technical term used correctly counts as correct.
   - A missing analogy, example, or "simple wording" is never a gap. Do not grade style.
   - If a term stands in for a core step and you cannot tell if the step is understood, ask one direct follow-up question about that step. Do not mark it wrong.
   - The scope gate (§6.2) applies.
4. **Feedback tone**: peer to peer, direct, brief. No child-level wording, no forced metaphor, no filler praise. Add an example or analogy to your feedback only when it is the fastest way to fix one specific confusion.
5. Re-explain only the missed or confused parts. Ask the learner to explain those parts again.
6. Repeat until ⚠️ and ❌ have no core gaps (max 4 rounds; after that, record the gap as a weak point and move on).

Record each round in the session note.

## 7. After each section → one-page cheat sheet (phase = cheatsheet)

Write `Cheat Sheets/Lx-Sy <Section>.md` from `templates/Cheat Sheet.md`, at most one printed page:
one-line definition / core concepts / real example / common mistakes / checklist before use / 5 self-test questions (answers in a collapsed callout `> [!note]- Answers`).
Link the section's explainer page (§6.3) under the title. The 5 self-test questions cover the section's objectives and must be answerable from this section's lesson and earlier ones (§6.2).

Then close the section:

1. **Check the evidence.** The section is complete only if the learner's exercise and restatement meet its evidence items. If one is not met, re-teach that part and check again. Record which evidence items were met in the session note.
2. Mark it completed: `python "<skill dir>/scripts/growth_map.py" complete "<learning root>" "<Topic>" <Lx-Sy>`. It updates `completed` in Progress.md and prints what is ready next.
3. Register the section in the review schedule (§10.2).
4. Show the cheat sheet and the ready list. Set `section` to the next section (the learner's choice if several are ready). If the script says the level is complete → phase = exam.

## 8. After each level → examiner (phase = exam)

- You are the examiner. **Ask exactly one question per message**, ordered easy → hard (about 6–10 questions: recall → explain → apply → debug/analyse → design). Do not give hints or the answer in the question message.
- **Exam scope** = this level's cheat sheets and earlier levels. Plan the questions from the level's sections: cover every section's evidence at least once, at the section's depth (a `Use` section gets an apply or debug question, not only recall). Run the scope gate (§6.2) on every question before you ask it. If a question turns out to be outside the taught set, cancel it and replace it; do not count it in the average.
- Feedback uses the tone rule of §6.4: direct, peer to peer, content only. When you re-explain a concept, add a visual (§6.3).
- After each answer reply with:
  - Score: n/10
  - ✅ What is correct
  - ❌ What is wrong
  - 🧩 What is incomplete
  - Then re-teach **only the parts the learner has not mastered** (do not repeat what they got right). If the gap is conceptual, run the Feynman loop (§6.4) on it.
  - Then the next question (still one).
- Log every question in `Exams/Lx Exam.md` (question, answer summary, score, gaps) and update `exam_question`.
- Pass rule (default; the map's pass criteria override it): average ≥ 8/10, no core question < 6, the level's exercise done. Pass → level+1, phase=learn, `section` = the first ready section of the new level (`growth_map.py ready`), update Learning Index. Fail → phase=remediate: write the weak points, plan 1–2 remediation sessions, then re-test only the failed questions.

## 9. End of session

- Append a `## Summary` to the session note: done, scores, weak points, tomorrow's suggested objective. Set `minutes:` in the session note's frontmatter to the approximate study time (it drives the heat map).
- Add one line to the `Progress.md` progress log; set `last_session`, `sessions_done`.
- Refresh the dashboard: `python "<skill dir>/scripts/progress_report.py" "<learning root>" "<Topic>"`. It writes the overall and per-level progress bars, study time against the planned minutes, the ready sections, study days, streak, review counts, a weekly heat map and a Mermaid diagram of the section graph (done / current / ready / locked) into Progress.md. Also run it after a level exam ends. Show the learner the overall line.
- If reviews come due while the session is still open (short offsets such as minutes), run them before you end (§10.3).
- Tell the learner when the next review is due: `python "<skill dir>/scripts/review_schedule.py" next "<learning root>"`.
- Update `Learner Profile.md` only with durable patterns, each with a date and its evidence (e.g. "mixes up blocking and non-blocking assignments", "worked examples before rules work well"). Record direct feedback from the learner about how to teach as a preference.

## 10. Forgetting-curve review schedule

Memory fades fast after learning and more slowly after each review (the Ebbinghaus forgetting curve). So every learned section is reviewed at fixed offsets **from the first time it was learned**: by default 1, 2, 4, 7, 15, 30, 90 and 180 days later. This is on by default.

### 10.1 Settings (`Learning Config.md` frontmatter)

| Key | Default | Meaning |
|---|---|---|
| `review_enabled` | `true` | `false` turns scheduled reviews off: nothing is planned and nothing is run. Weak-point review (§4) still happens. |
| `review_intervals` | `[1d, 2d, 4d, 7d, 15d, 30d, 90d, 180d]` | Offsets from the first learning session. Units `w d h m s`, combinable: `30s`, `20m`, `10h`, `1d 10h 20m 30s`. |
| `review_max` | `all` | Number of reviews per section. `all` = one per interval; a smaller number uses the first N intervals; a larger number adds reviews every `review_then_every` after the last interval; `forever` keeps adding them. |
| `review_then_every` | `180d` | Gap for those extra reviews. |

Day-only offsets are due on that calendar day (so a daily run in the morning catches a section learned yesterday afternoon). Offsets with hours, minutes or seconds are due at that exact time. When the learner asks to change the schedule, edit `Learning Config.md`; the change applies to sections learned afterwards.

Do all date arithmetic with the script, not by hand.

### 10.2 Registering a section

When a section's cheat sheet is written (§7), run:

```
python "<skill dir>/scripts/review_schedule.py" add "<learning root>" "<Topic> Lx-Sy" "<Topic>" --learned "YYYY-MM-DD HH:MM"
```

`--learned` = the time the section's lesson was first taught (from the session note; use the current time if it was taught in this session). The script writes every planned review into `Review Schedule.md` and prints the due times. Do not edit that file by hand. If reviews are disabled, the script plans nothing; that is expected.

### 10.3 Running a review

- Get the due list with `due` (add `--json` if you need to parse it). If an item has several overdue reviews, it is reviewed once; the script marks the older ones `skipped`.
- Per due item: 2–4 questions, one per message, from that section's cheat-sheet self-test and new variants of it. The scope gate (§6.2) applies. Go from recall to apply. No hints in the question.
- After the answers: one score n/10 for the item, ✅ / ⚠️ / ❌ in the tone of §6.4, and a short re-teach of only what was missed (with a visual if a concept is unclear, §6.3).
- Record it: `python "<skill dir>/scripts/review_schedule.py" done "<learning root>" "<Topic> Lx-Sy" --score N`, and write a `## Review` entry in the session note (item, review number, questions, answer summary, score, gaps).
- Score < 6 → add a weak point to that topic's `Progress.md`. Do not reset or shift the schedule; the next offset still counts from the first learning session.
- Many items due: spend at most about a third of `daily_minutes` on reviews; do the oldest due first. The rest stays due and is picked up at the next run.
- A review done before it is due does not count. `done` refuses it; that is expected.

### 10.4 Automated scheduling

- The **daily task** (`examples/daily-learning-task.md`) runs once a day: due reviews first, then new material. With the default day-based intervals, nothing else is needed.
- Offsets shorter than a day need a more frequent **review-check task** (`examples/review-check-task.md`), for example hourly. It runs `due` first and ends silently if nothing is due. `due` exits 0 when something is due and 2 when nothing is, so a wrapper script can skip starting the agent.
- Offsets shorter than the check period (for example `30s` or `20m`) can only happen while the learner is in the session: after registering a section, if a review falls due before the session ends, run it then.
- `next` prints the next due time, for schedulers that wake at a given time.

