# Growth map quality standard

Read this before you build or change a growth map (SKILL.md §5). After writing the map, run `scripts/growth_map.py check` and fix every error and warning you agree with.

The depth scale, the "can …" objective rule and the evidence rule are adapted from the skill-tree generator in [MapFlow](https://github.com/rongyan-123/MapFlow) (MIT).

## 1. Levels and sections

- **Levels (L1–L5) are stages of the route.** A level ends with an exam. Use the five stages: complete beginner → beginner → competent → advanced → can run a project alone.
- **Sections are the units you teach.** A section is one connected cluster of ideas worth about 30–45 minutes or more. Merge thin sections; split a section only when it holds two goals that can be learned and checked separately.
- **Depth (§3) is not a level.** Depth says how deep one section goes. A beginner level can hold an `Understand` section; an advanced level can hold a `Recognize` section.

## 2. Prerequisites (the DAG)

- `Needs:` lists the sections that must be completed first, or `none`.
- A need is a **real learning dependency**: the section cannot be learned well without it. "Same technology" or "comes earlier in a book" is not a dependency.
- Needs point to the same or an earlier level, never to a later one. No cycles.
- Do not add needs to make the map look like one chain. Two sections that only share a parent are siblings and can be learned in either order.
- Check every section with `Needs: none` above L1: is it really independent, is its foundation outside the topic, or is a link missing?
- Prefer simple branches. Do not add structure for its own sake.

## 3. Depth (one per section)

| Depth | The learner can … | Typical verbs | Typical minutes |
|---|---|---|---|
| `Recognize` | name it, say when it is needed and when it can wait | identify, list, tell apart | 20–40 |
| `Understand` | explain the mechanism, its limits and one typical mistake | explain, compare, draw, predict | 30–60 |
| `Use` | do it without copying, in a standard situation, end to end | implement, configure, measure, decode | 40–90 |
| `Transfer` | redo it when the constraints change, and justify the trade-off | design, choose, adapt, evaluate | 60–120 |
| `DeepMastery` | teach it, review others' work, define good practice | teach, review, define | 90+ |

Write the depth with a reason: `- Depth: Use — <why this depth and not the one below or above>`. "Important" or "needed" is not a reason.

## 4. Objectives (2–4 per section)

- Each starts with "Can …" and describes something a third person can observe.
- Never use: understand, know, be familiar with, master, learn about (Chinese: 了解, 熟悉, 掌握, 知道, 懂得, 体会). Replace them with what the learner does.
- Verbs match the depth: a `Recognize` section does not ask the learner to implement; a `Use` section is not satisfied by an explanation alone.

| Bad | Good |
|---|---|
| Understand pull-up resistors | Can explain why the bus reads high when nobody drives it |
| Know the START condition | Can mark every START and STOP in a given waveform |
| Master register reads | Can write the full byte sequence to read 2 bytes from register 0x0D |

## 5. Evidence (2–5 per section)

Evidence is the **acceptance check**: what the learner produces that shows the objectives are met. It is used by the exercise, the Feynman judging, the cheat-sheet self-test and the exam.

- Each item is a concrete product or performance: an explanation in their own words, a drawing or timing diagram, a prediction, a decoded capture, a working command or program with its output, a diagnosis of a broken example, a comparison with a reasoned choice.
- Never: "finished the course", "read the chapter", "watched the video", "understood it".
- Match the depth: `Recognize` → lists or tells apart; `Understand` → explains or predicts; `Use` → produces something that works; `Transfer` → adapts under a new constraint and justifies it.

## 6. Key concepts (2–5 per section)

Terms specific to this section, for search and review. Not generic words like "programming" or "basics". If two sections have the same concept list, consider merging them.

## 7. Section block format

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

## 8. Self-check before showing the map

- [ ] Every section has depth + reason, needs, minutes, 2–5 key concepts, 2–4 objectives, 2–5 evidence items.
- [ ] Objectives start with "Can …" and use no vague verbs; their verbs fit the depth.
- [ ] Evidence is observable and fits the depth.
- [ ] Every need is a real dependency; no need points to a later level; no cycles.
- [ ] Each level's sections together cover that level's pass criteria; each level has an exercise.
- [ ] `growth_map.py check` passes.

## 9. The evidence rule

A generated map, lesson, explainer page or cheat sheet is a plan, not proof of learning. Mark a section completed only from the learner's own work that meets its evidence. Never complete a section because you produced text or code for it.
