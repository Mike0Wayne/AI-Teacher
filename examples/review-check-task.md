---
name: review-check
description: Run the learning reviews that are due right now
---

<!--
Optional. Only needed when Learning Config.md has offsets shorter than a day
(hours / minutes / seconds). Schedule it as often as your shortest offset needs
(for example every 30 minutes or every hour). To avoid starting the agent when
nothing is due, a wrapper can run the script first:

  python ~/.claude/skills/learning-harness/scripts/review_schedule.py due "<learning root>" && claude -p "$(cat review-check-task.md)"

(`due` exits 0 when something is due and 2 when nothing is.)
-->

Use the `learning-harness` skill. The learning root is `<learning root>`.

1. Run `python <skill dir>/scripts/review_schedule.py due "<learning root>"`. If it prints "no reviews due" or "review schedule disabled", stop and end the turn without a message.
2. Otherwise follow §10.3 "Running a review" for each due item: questions one at a time, only from material already taught, then record the result with `done`.
3. Write the structured record in today's session note. Do not teach new sections in this run. Do not commit or push.
