# Researching a new topic

Read this during onboarding (SKILL.md §5) before you estimate the study time and build the growth map. The source categories are adapted from the skill-tree generator in [MapFlow](https://github.com/rongyan-123/MapFlow) (MIT).

## 1. Rules

1. **Search for the learner's goal, not just the topic.** "I2C" for "debug waveforms with a logic analyzer" needs different sources from "I2C" for "write a Linux driver". Put the goal in the queries.
2. **Wide first, then narrow.** Start with whole-route sources (roadmaps, syllabi, official guides), then search for individual modules.
3. **Every level is backed by at least one source.** Record the URL in `Growth Map.md` under "Sources". Never invent a source or a number.
4. **Prefer recent and primary.** Official documentation and specifications first; material from the last two years when the field moves fast; well-maintained repositories over unmaintained ones.
5. **Write down disagreements.** If sources disagree on order or scope, say which you followed and why, in one line.

## 2. Source types

| Type | Examples | Use it for |
|---|---|---|
| Official and primary | the specification, official docs and tutorials, vendor application notes | correct facts, terminology, recommended order |
| Structured learning routes | roadmap.sh, university syllabi (MIT OCW, Coursera, edX course outlines), freeCodeCamp, The Odin Project | level structure, scope, typical hours |
| Practice ecosystems | GitHub "awesome" lists, example repositories, exercise collections | exercises and evidence ideas |
| Community knowledge | well-known books' tables of contents, Stack Overflow top questions, forum FAQs | common mistakes, what learners get stuck on |
| Job requirements | job postings and competency lists for the learner's target role | which skills need `Use` or `Transfer` depth |

## 3. Query templates

Replace `<topic>` and `<goal>`.

- `<topic> roadmap` · `<topic> learning path <goal>`
- `<topic> official tutorial` · `<topic> specification pdf`
- `<topic> syllabus` · `<topic> course outline hours`
- `<topic> common mistakes` · `<topic> beginner pitfalls`
- `<topic> exercises` · `awesome <topic> github`
- `<goal> <topic> job requirements`

## 4. Time estimate

- Give a range per level and a total, with the minutes-per-day assumption.
- Base it on course hours and syllabus sizes from the sources; adjust for the learner's background and say how.
- Cross-check: the sum of section `Minutes:` should fall inside the level's range.

## 5. If web search is not available

Say so to the learner and in `Growth Map.md`: "time estimate not checked against sources". Use only sources you are sure exist (for example the official specification), mark them "cited from memory, not re-checked", and plan to check them in a later session.
