#!/usr/bin/env python3
"""Progress indicator + study heat map for a learning-harness topic.

Reads the topic's notes and writes a dashboard block into
`<root>/Topics/<Topic>/Progress.md`, between these markers:

    <!-- progress:start -->
    ...generated...
    <!-- progress:end -->

Everything outside the markers is left alone. If the markers are missing, the
block is inserted under the first `# ` heading.

Usage
  progress_report.py ROOT TOPIC [--weeks N] [--today YYYY-MM-DD] [--print]
  (default weeks: from the week the topic started, at least 4, at most 26)

What it reads
  Progress.md frontmatter   level, section, phase, status, sessions_done
  Growth Map.md             sections and prerequisites (parsed by growth_map.py)
  Exams/Lx Exam.md          frontmatter result / average (optional)
  Sessions/YYYY-MM-DD.md    one file per study day; `minutes:` in the
                            frontmatter if present, otherwise the number of
                            recorded entries is used as the day's activity
  Review Schedule.md        reviews done per day and the next due review

Output is plain Markdown (Unicode bars and emoji squares), so it needs no
Obsidian plugin and also renders on GitHub. Python 3.8+, standard library only.
"""
import argparse
import datetime as dt
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import growth_map as gm  # noqa: E402  (same folder)

START, END = "<!-- progress:start -->", "<!-- progress:end -->"
HEAT = ["⬜", "🟨", "🟧", "🟥"]          # none, light, medium, heavy
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
PLACEHOLDER_END = (":", "：", "—", "-")


def frontmatter(path):
    if not path.exists():
        return {}
    m = re.match(r"^---\s*\n(.*?)\n---", path.read_text(encoding="utf-8"), re.S)
    out = {}
    if m:
        for line in m.group(1).splitlines():
            km = re.match(r"^([A-Za-z_]+)\s*:\s*(.*?)\s*$", line)
            if km:
                out[km.group(1)] = km.group(2).strip("'\"")
    return out


def bar(done, total, width=20):
    if total <= 0:
        return "`" + "░" * width + "`"
    filled = round(width * done / total)
    return "`" + "█" * filled + "░" * (width - filled) + "`"


def pct(done, total):
    return f"{round(100 * done / total)}%" if total else "—"


def activity_by_day(topic_dir):
    """({date: value}, unit) — minutes if any session note records them, else entry counts."""
    minutes, entries = {}, {}
    for f in sorted((topic_dir / "Sessions").glob("*.md")):
        try:
            day = dt.date.fromisoformat(f.stem[:10])
        except ValueError:
            continue
        fm = frontmatter(f)
        if re.fullmatch(r"\d+(\.\d+)?", fm.get("minutes", "")):
            minutes[day] = float(fm["minutes"])
        text = f.read_text(encoding="utf-8")
        body = re.sub(r"^---\s*\n.*?\n---", "", text, count=1, flags=re.S)
        n = 0
        for line in body.splitlines():
            m = re.match(r"^\s*[-*]\s+(.*\S)\s*$", line)
            if m and not m.group(1).endswith(PLACEHOLDER_END) and not m.group(1).startswith("[["):
                n += 1
        entries[day] = max(n, 1)
    if minutes:
        return minutes, "minutes"
    return entries, "entries"


def review_rows(root, topic):
    path = root / "Review Schedule.md"
    rows = []
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 9 and cells[1] == topic and cells[0] != "Item":
            rows.append(dict(zip(["item", "topic", "learned", "n", "offset", "due", "status", "reviewed", "score"], cells)))
    return rows


def heat_level(value, peak):
    if value <= 0:
        return 0
    if value <= peak / 3:
        return 1
    if value <= 2 * peak / 3:
        return 2
    return 3


def heat_map(activity, today, weeks):
    end = today + dt.timedelta(days=6 - today.weekday())             # Sunday of this week
    start = end - dt.timedelta(days=7 * weeks - 1)                     # Monday, N weeks back
    peak = max([v for d, v in activity.items() if start <= d <= end] or [0])
    cols = [start + dt.timedelta(days=7 * i) for i in range(weeks)]
    head = [f"{c.month}/{c.day}" for c in cols]   # Monday of each week
    lines = ["| | " + " | ".join(head) + " |", "|---|" + ":-:|" * weeks]
    for wd in range(7):
        row = []
        for c in cols:
            day = c + dt.timedelta(days=wd)
            row.append(" " if day > today else HEAT[heat_level(activity.get(day, 0), peak)])
        lines.append(f"| {WEEKDAYS[wd]} | " + " | ".join(row) + " |")
    return lines, peak


def streak(days, today):
    s, d = 0, today
    if d not in days:
        d -= dt.timedelta(days=1)          # today not studied yet: count up to yesterday
    while d in days:
        s += 1
        d -= dt.timedelta(days=1)
    return s


def build(root, topic, weeks, today):
    tdir = root / "Topics" / topic
    fm = frontmatter(tdir / "Progress.md")
    phase, status = fm.get("phase", "learn"), fm.get("status", "active")
    level_titles, sections, _ = gm.parse_map(tdir / "Growth Map.md")
    raw_fm = gm.frontmatter(tdir / "Progress.md")
    level = gm.current_level(raw_fm)
    done_ids = gm.completed_set(raw_fm, sections)
    section = fm.get("section", "1")
    if section.isdigit():
        section = f"L{level}-S{section}"
    levels = {}
    for sec in sections:
        levels[sec.level] = levels.get(sec.level, 0) + 1
    done = {lv: sum(1 for x in sections if x.level == lv and x.id in done_ids) for lv in levels}
    total_n, done_n = sum(levels.values()), sum(done.values())
    total_min = sum(x.minutes or 0 for x in sections)
    done_min = sum(x.minutes or 0 for x in sections if x.id in done_ids)

    out = [START, f"## Progress dashboard", "",
           f"*Generated {today.isoformat()} by `progress_report.py`; do not edit inside this block.*", ""]
    where = "finished" if status == "done" else f"{section} · phase `{phase}`"
    out.append(f"**Overall** {bar(done_n, total_n)} **{pct(done_n, total_n)}** "
               f"({done_n}/{total_n} sections) · now: {where}")
    if total_min and all(x.minutes for x in sections):
        out.append("")
        out.append(f"**Study time** {bar(done_min, total_min)} **{pct(done_min, total_min)}** "
                   f"(~{done_min / 60:.1f} of ~{total_min / 60:.1f} h planned)")
    ready = gm.ready_sections(sections, done_ids, level) if status != "done" else []
    if ready:
        out.append("")
        out.append("**Ready to learn:** " + ", ".join(f"{x.id} {x.title}" for x in ready))
    out.append("")
    if levels:
        out += ["| Level | Sections | | Status |", "|---|---|---|---|"]
        for lv in sorted(levels):
            n, d = levels[lv], done[lv]
            exam = frontmatter(tdir / "Exams" / f"L{lv} Exam.md")
            m = re.search(r"\d+(?:\.\d+)?", exam.get("average", ""))
            avg = m.group(0) if m else ""
            if status == "done" or lv < level:
                st = "✅ passed" + (f" (exam avg {avg})" if avg else "")
            elif lv == level:
                st = {"exam": "📝 exam", "remediate": "🔁 remediation"}.get(phase, "📖 learning")
                if avg and phase in ("exam", "remediate"):
                    st += f" (avg so far {avg})"
            else:
                st = "⏳ not started"
            out.append(f"| L{lv} | {bar(d, n, 10)} | {d}/{n} | {st} |")
        out.append("")
    else:
        out += ["*No sections found in Growth Map.md (expected `### L1-S1 Title` blocks under `## L1 ...` headings).*", ""]

    activity, unit = activity_by_day(tdir)
    reviews = review_rows(root, topic)
    done_rev = [r for r in reviews if r["status"] == "done"]
    if unit == "entries":
        for r in done_rev:
            try:
                d = dt.date.fromisoformat(r["reviewed"][:10])
                activity[d] = activity.get(d, 0) + 1
            except ValueError:
                pass
    days = {d for d, v in activity.items() if v > 0}
    stats = [f"study days: **{len(days)}**", f"current streak: **{streak(days, today)}** d",
             f"sessions: **{fm.get('sessions_done', len(days))}**"]
    if reviews:
        pending = sorted([r for r in reviews if r["status"] == "pending"], key=lambda r: r["due"])
        due_now = [r for r in pending if r["due"][:10] <= today.isoformat()]
        stats.append(f"reviews done: **{len(done_rev)}/{len(reviews)}**")
        if due_now:
            stats.append(f"due now: **{len(due_now)}**")
        elif pending:
            stats.append(f"next review: **{pending[0]['due']}** ({pending[0]['item']})")
    out += [" · ".join(stats), ""]

    grid, peak = heat_map(activity, today, weeks)
    what = "study minutes" if unit == "minutes" else "recorded entries (+1 per review done)"
    out += [f"### Study heat map (last {weeks} weeks)", ""] + grid + [
        "", f"{HEAT[0]} none · {HEAT[1]} light · {HEAT[2]} medium · {HEAT[3]} heavy — "
            f"by {what}; busiest day = {peak:g}"]
    if sections:
        out += ["", "### Learning map", "", "Green = done · orange = current · pale = ready · grey = locked "
                "(arrows = prerequisites).", ""]
        out += gm.mermaid(level_titles, sections, done_ids, level, section)
    out.append(END)
    return "\n".join(out)


def write_block(progress, block):
    text = progress.read_text(encoding="utf-8")
    if START in text and END in text:
        pre, rest = text.split(START, 1)
        _, post = rest.split(END, 1)
        return pre + block + post
    lines = text.splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line.startswith("# "):
            # after the heading and the paragraph right below it (e.g. the links line)
            j = i + 1
            while j < len(lines) and lines[j].strip() == "":
                j += 1
            while j < len(lines) and lines[j].strip() != "" and not lines[j].startswith("#"):
                j += 1
            return "".join(lines[:j]).rstrip("\n") + "\n\n" + block + "\n\n" + "".join(lines[j:]).lstrip("\n")
    return text.rstrip("\n") + "\n\n" + block + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("root"); p.add_argument("topic")
    p.add_argument("--weeks", type=int, help="weeks to show (default: since the topic started, 4..26)")
    p.add_argument("--today")
    p.add_argument("--print", action="store_true", help="print the block instead of writing Progress.md")
    a = p.parse_args(argv)
    root = Path(a.root)
    progress = root / "Topics" / a.topic / "Progress.md"
    if not progress.exists():
        raise SystemExit(f"error: {progress} not found")
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    if a.weeks is None:
        try:
            started = dt.date.fromisoformat(frontmatter(progress).get("started", "")[:10])
            a.weeks = max(4, min(26, (today - started).days // 7 + 2))
        except ValueError:
            a.weeks = 12
    if not 1 <= a.weeks <= 104:
        raise SystemExit("error: --weeks must be 1..104")
    block = build(root, a.topic, a.weeks, today)
    if a.print:
        print(block)
    else:
        progress.write_text(write_block(progress, block), encoding="utf-8")
        print(f"updated {progress}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
