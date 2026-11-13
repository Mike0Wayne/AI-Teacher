---
title: Learning Config
tags: [learning, config]
# Forgetting-curve review schedule (see SKILL.md §10).
review_enabled: true          # false = no scheduled reviews
# Each offset is measured from the FIRST learning session of a section.
# Units: w d h m s, combinable, e.g. 30s, 20m, 10h, 1d, "1d 10h 20m 30s".
review_intervals: [1d, 2d, 4d, 7d, 15d, 30d, 90d, 180d]
review_max: all               # all = one review per interval | a number | forever
review_then_every: 180d       # gap after the last interval when review_max is larger, or forever
---

# Learning config

Settings for the learning harness. Change the values in the frontmatter above.

- `review_enabled`: turn the review schedule on or off.
- `review_intervals`: when each review happens, counted from the first time a section was learned (not from the previous review). Day-only offsets (`1d`, `2w`) are due on that calendar day; offsets with hours, minutes or seconds are due at that exact time.
- `review_max`: how many reviews per section. `all` = one per interval. A number smaller than the list uses the first N intervals; a larger number adds reviews every `review_then_every` after the last interval. `forever` keeps adding them.
- `review_then_every`: the gap for those extra reviews.

Changes apply to sections learned after the change. Sections already scheduled keep their plan.
