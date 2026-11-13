#!/usr/bin/env python3
"""Forgetting-curve review schedule for the learning harness.

Stores one row per planned review in `<root>/Review Schedule.md` (a Markdown
table, readable in Obsidian). Settings come from the frontmatter of
`<root>/Learning Config.md`; defaults are used when it is missing.

Every review offset is measured from the FIRST learning session of an item,
not from the previous review.

Commands
  add   ROOT ITEM TOPIC [--learned TIME]   plan all reviews for a newly learned item
  due   ROOT [--now TIME] [--json]         list reviews that are due (exit 0 = some due, 2 = none)
  done  ROOT ITEM [--score N] [--now TIME] record a review of ITEM
  next  ROOT [--now TIME]                  print the next pending due time (for schedulers)
  list  ROOT [--item ITEM]                 print the schedule

TIME format: "YYYY-MM-DD", "YYYY-MM-DD HH:MM" or "YYYY-MM-DD HH:MM:SS" (local time).
Interval format: a number + unit, units combined freely: 30s, 20m, 10h, 1d, 2w,
"1d 10h 20m 30s". Offsets made only of days/weeks are due on that calendar day;
offsets with an hour, minute or second part are due at that exact time.

Python 3.8+, standard library only.
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

CONFIG_FILE = "Learning Config.md"
SCHEDULE_FILE = "Review Schedule.md"
DEFAULTS = {
    "review_enabled": True,
    "review_intervals": ["1d", "2d", "4d", "7d", "15d", "30d", "90d", "180d"],
    "review_max": "all",          # "all" | integer | "forever"
    "review_then_every": "180d",  # gap added after the last listed interval
}
UNIT_SECONDS = {"w": 604800, "d": 86400, "h": 3600, "m": 60, "s": 1}
COLUMNS = ["Item", "Topic", "Learned", "#", "Offset", "Due", "Status", "Reviewed", "Score"]
HEADER = (
    "---\ntitle: Review Schedule\ntags: [learning, review]\n---\n\n"
    "# Review schedule\n\n"
    "Managed by `scripts/review_schedule.py`. One row per planned review; offsets are measured "
    "from the first learning session. Edit settings in [[Learning Config]], not here.\n\n"
)


# ---------- parsing helpers ----------

def parse_time(text):
    text = text.strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d"):
        try:
            return dt.datetime.strptime(text, fmt)
        except ValueError:
            pass
    raise SystemExit(f"error: cannot read time {text!r}; use YYYY-MM-DD[ HH:MM[:SS]]")


def parse_interval(text):
    """Return (seconds, whole_days) for '1d 10h 20m 30s'."""
    s = str(text).strip().lower().replace(" ", "")
    parts = re.findall(r"(\d+)([wdhms])", s)
    if not parts or "".join(n + u for n, u in parts) != s:
        raise SystemExit(f"error: cannot read interval {text!r}; use e.g. 1d, 10h, 20m, 30s, '1d 10h'")
    seconds = sum(int(n) * UNIT_SECONDS[u] for n, u in parts)
    if seconds <= 0:
        raise SystemExit(f"error: interval {text!r} must be greater than zero")
    whole_days = all(u in "wd" for _, u in parts)
    return seconds, whole_days


def fmt_interval(seconds):
    out = []
    for unit in "dhms":
        n, seconds = divmod(seconds, UNIT_SECONDS[unit])
        if n:
            out.append(f"{n}{unit}")
    return " ".join(out) or "0s"


def parse_scalar(v):
    v = v.strip()
    if v.startswith("[") and v.endswith("]"):
        return [x.strip().strip("'\"") for x in v[1:-1].split(",") if x.strip()]
    low = v.strip("'\"").lower()
    if low in ("true", "yes", "on"):
        return True
    if low in ("false", "no", "off"):
        return False
    return v.strip("'\"")


def load_config(root):
    cfg = dict(DEFAULTS)
    path = root / CONFIG_FILE
    if not path.exists():
        return cfg
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    if not m:
        return cfg
    lines = m.group(1).splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        km = re.match(r"^([A-Za-z_]+)\s*:\s*(.*)$", line)
        if km:
            key, val = km.group(1), km.group(2)
            if val.strip() == "":  # block list: "- 1d" lines
                items = []
                while i + 1 < len(lines) and re.match(r"^\s*-\s+", lines[i + 1]):
                    i += 1
                    items.append(re.sub(r"^\s*-\s+", "", lines[i]).split("#")[0].strip().strip("'\""))
                cfg[key] = items
            else:
                cfg[key] = parse_scalar(val.split(" #")[0])
        i += 1
    return cfg


def plan_offsets(cfg):
    """List of (seconds, whole_days) offsets from the first learning session."""
    base = [parse_interval(x) for x in cfg["review_intervals"]]
    if not base:
        raise SystemExit("error: review_intervals is empty")
    mx = str(cfg.get("review_max", "all")).lower()
    if mx in ("all", "forever"):
        return base
    try:
        n = int(mx)
    except ValueError:
        raise SystemExit(f"error: review_max must be all, forever or a number, not {mx!r}")
    if n < 1:
        raise SystemExit("error: review_max must be at least 1")
    if n <= len(base):
        return base[:n]
    out = list(base)
    step, step_days = parse_interval(cfg["review_then_every"])
    while len(out) < n:
        last, last_days = out[-1]
        out.append((last + step, last_days and step_days))
    return out


def due_value(learned, offset, whole_days):
    if whole_days:
        return (learned.date() + dt.timedelta(seconds=offset)).isoformat()
    return (learned + dt.timedelta(seconds=offset)).strftime("%Y-%m-%d %H:%M:%S")


def is_due(due, now):
    if len(due) == 10:
        return dt.date.fromisoformat(due) <= now.date()
    return parse_time(due) <= now


def due_sort_key(due):
    return parse_time(due) if len(due) > 10 else parse_time(due + " 00:00:00")


# ---------- schedule file ----------

def load_rows(root):
    path = root / SCHEDULE_FILE
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != len(COLUMNS) or cells[0] == "Item" or set(cells[0]) <= set("-: "):
            continue
        rows.append(dict(zip(COLUMNS, cells)))
    return rows


def save_rows(root, rows):
    rows.sort(key=lambda r: (due_sort_key(r["Due"]), r["Item"], int(r["#"])))
    lines = ["| " + " | ".join(COLUMNS) + " |", "|" + "---|" * len(COLUMNS)]
    for r in rows:
        lines.append("| " + " | ".join(r.get(c, "").replace("|", "/") for c in COLUMNS) + " |")
    (root / SCHEDULE_FILE).write_text(HEADER + "\n".join(lines) + "\n", encoding="utf-8")


def make_row(item, topic, learned, n, offset, whole_days):
    return {
        "Item": item, "Topic": topic, "Learned": learned.strftime("%Y-%m-%d %H:%M:%S"),
        "#": str(n), "Offset": fmt_interval(offset), "Due": due_value(learned, offset, whole_days),
        "Status": "pending", "Reviewed": "", "Score": "",
    }


# ---------- commands ----------

def cmd_add(root, args, cfg):
    if not cfg["review_enabled"]:
        print("review schedule disabled (review_enabled: false); nothing planned")
        return 0
    rows = load_rows(root)
    if any(r["Item"] == args.item for r in rows):
        print(f"{args.item}: already scheduled; not changed")
        return 0
    learned = parse_time(args.learned) if args.learned else dt.datetime.now().replace(microsecond=0)
    new = [make_row(args.item, args.topic, learned, i + 1, off, wd)
           for i, (off, wd) in enumerate(plan_offsets(cfg))]
    save_rows(root, rows + new)
    print(f"{args.item}: {len(new)} reviews planned")
    for r in new:
        print(f"  #{r['#']}  +{r['Offset']:<12} due {r['Due']}")
    return 0


def due_groups(rows, now):
    """Per item: the latest due pending row, plus earlier due pending rows it replaces."""
    groups = {}
    for r in rows:
        if r["Status"] == "pending" and is_due(r["Due"], now):
            groups.setdefault(r["Item"], []).append(r)
    out = []
    for item, rs in groups.items():
        rs.sort(key=lambda r: int(r["#"]))
        out.append({"item": item, "topic": rs[-1]["Topic"], "review": int(rs[-1]["#"]),
                    "due": rs[-1]["Due"], "learned": rs[-1]["Learned"],
                    "replaces": [int(r["#"]) for r in rs[:-1]]})
    out.sort(key=lambda g: due_sort_key(g["due"]))
    return out


def cmd_due(root, args, cfg):
    if not cfg["review_enabled"]:
        print("[]" if args.json else "review schedule disabled")
        return 2
    now = parse_time(args.now) if args.now else dt.datetime.now()
    groups = due_groups(load_rows(root), now)
    if args.json:
        print(json.dumps(groups, ensure_ascii=False, indent=2))
    elif not groups:
        print("no reviews due")
    else:
        for g in groups:
            extra = f" (overdue reviews {g['replaces']} will be marked skipped)" if g["replaces"] else ""
            print(f"{g['item']} [{g['topic']}]  review #{g['review']}  due {g['due']}{extra}")
    return 0 if groups else 2


def cmd_done(root, args, cfg):
    now = parse_time(args.now) if args.now else dt.datetime.now().replace(microsecond=0)
    rows = load_rows(root)
    mine = sorted([r for r in rows if r["Item"] == args.item], key=lambda r: int(r["#"]))
    if not mine:
        raise SystemExit(f"error: {args.item!r} is not in the schedule")
    due = [r for r in mine if r["Status"] == "pending" and is_due(r["Due"], now)]
    if not due:
        print(f"{args.item}: no review due now; nothing recorded (an early extra review does not change the plan)")
        return 2
    stamp = now.strftime("%Y-%m-%d %H:%M:%S")
    for r in due[:-1]:
        r["Status"], r["Reviewed"] = "skipped", stamp
    target = due[-1]
    target["Status"], target["Reviewed"] = "done", stamp
    target["Score"] = "" if args.score is None else f"{args.score:g}"
    if str(cfg.get("review_max", "all")).lower() == "forever" and target is mine[-1]:
        step, step_days = parse_interval(cfg["review_then_every"])
        last_off, last_days = parse_interval(target["Offset"].replace(" ", ""))
        learned = parse_time(target["Learned"])
        rows.append(make_row(args.item, target["Topic"], learned, int(target["#"]) + 1,
                             last_off + step, last_days and step_days))
    save_rows(root, rows)
    nxt = [r for r in rows if r["Item"] == args.item and r["Status"] == "pending"]
    nxt_txt = f"next review #{nxt[0]['#']} due {nxt[0]['Due']}" if nxt else "no reviews left"
    skipped = f"; skipped {[int(r['#']) for r in due[:-1]]}" if len(due) > 1 else ""
    print(f"{args.item}: review #{target['#']} done{skipped}; {nxt_txt}")
    return 0


def cmd_next(root, args, cfg):
    if not cfg["review_enabled"]:
        print("review schedule disabled")
        return 2
    pending = [r for r in load_rows(root) if r["Status"] == "pending"]
    if not pending:
        print("no pending reviews")
        return 2
    r = min(pending, key=lambda r: due_sort_key(r["Due"]))
    print(f"{r['Due']}  {r['Item']}  review #{r['#']}")
    return 0


def cmd_list(root, args, cfg):
    rows = load_rows(root)
    if args.item:
        rows = [r for r in rows if r["Item"] == args.item]
    print(f"review_enabled: {cfg['review_enabled']}; intervals: {', '.join(cfg['review_intervals'])}; "
          f"max: {cfg['review_max']}; then every: {cfg['review_then_every']}")
    for r in rows:
        print(f"{r['Due']:<19}  {r['Item']:<24} #{r['#']:<3} {r['Status']:<8} {r['Score']}")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add"); a.add_argument("root"); a.add_argument("item"); a.add_argument("topic")
    a.add_argument("--learned")
    d = sub.add_parser("due"); d.add_argument("root"); d.add_argument("--now"); d.add_argument("--json", action="store_true")
    o = sub.add_parser("done"); o.add_argument("root"); o.add_argument("item"); o.add_argument("--score", type=float)
    o.add_argument("--now")
    n = sub.add_parser("next"); n.add_argument("root"); n.add_argument("--now")
    li = sub.add_parser("list"); li.add_argument("root"); li.add_argument("--item")
    args = p.parse_args(argv)
    root = Path(args.root)
    if not root.is_dir():
        raise SystemExit(f"error: learning root {root} does not exist")
    cfg = load_config(root)
    if isinstance(cfg["review_intervals"], str):
        cfg["review_intervals"] = [cfg["review_intervals"]]
    return {"add": cmd_add, "due": cmd_due, "done": cmd_done, "next": cmd_next, "list": cmd_list}[args.cmd](root, args, cfg)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
