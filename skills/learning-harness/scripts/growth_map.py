#!/usr/bin/env python3
"""Growth map tools: parse, check, list ready sections, mark sections done, draw the map.

A growth map (`<root>/Topics/<Topic>/Growth Map.md`) has levels and sections:

    ## L1 Complete beginner
    ### L1-S1 What the bus is for
    - Depth: Understand — the rest of the topic builds on this mental model
    - Needs: none
    - Minutes: 40
    - Key concepts: master/slave, 7-bit address, SCL, SDA
    - Objectives:
      - Can explain why two wires are enough for many devices
      - Can split an address byte into address and R/W bit
    - Evidence:
      - Writes the first byte for address 0x50, read, in binary
      - Explains in own words what SCL and SDA each carry

Sections form a prerequisite graph (DAG): `Needs:` lists section ids that must
be completed first, or `none`. A section may only need sections of the same or
an earlier level. Field names may also be written in Chinese
(深度 / 前置 / 分钟 / 关键概念 / 目标 / 验收证据).

Older maps that only have "- S1 title" lines under "## L1" headings still work:
their sections are treated as a straight line (each needs the one before).

Progress comes from `Topics/<Topic>/Progress.md` frontmatter:
`completed: [L1-S1, L1-S2]` (if absent, it is derived from `level` / `section`).

Commands
  check    ROOT TOPIC            validate the map (exit 1 on errors)
  ready    ROOT TOPIC            sections that can be learned now
  complete ROOT TOPIC SECTION    mark SECTION completed in Progress.md, then show what is ready
  mermaid  ROOT TOPIC            print a Mermaid diagram of the map with status colours
  show     ROOT TOPIC SECTION    print one section's fields

Python 3.8+, standard library only.
"""
import argparse
import re
import sys
from pathlib import Path

DEPTHS = ["Recognize", "Understand", "Use", "Transfer", "DeepMastery"]
FIELD_ALIASES = {
    "depth": ["depth", "深度"],
    "needs": ["needs", "prerequisites", "前置"],
    "minutes": ["minutes", "estimated minutes", "分钟", "预计分钟"],
    "concepts": ["key concepts", "concepts", "关键概念"],
    "objectives": ["objectives", "learning objectives", "目标", "学习目标"],
    "evidence": ["evidence", "observable evidence", "验收证据", "证据"],
}
VAGUE = {
    "en": ["understand", "know", "be familiar", "familiar with", "master", "learn about", "be aware",
           "get to know", "have a feel"],
    "zh": ["了解", "熟悉", "掌握", "知道", "懂得", "体会"],
}
NO_EVIDENCE = ["finish the course", "watch the", "read the chapter", "complete the tutorial",
               "完成课程", "看完", "学完", "读完"]
SEC_ID = re.compile(r"^L(\d+)-S(\d+)$")


def field_key(name):
    n = name.strip().lower()
    for key, names in FIELD_ALIASES.items():
        if n in names:
            return key
    return None


class Section:
    def __init__(self, level, num, title, line):
        self.level, self.num, self.title, self.line = level, num, title.strip(), line
        self.id = f"L{level}-S{num}"
        self.depth = self.rationale = None
        self.needs = None              # None = field missing; [] = none
        self.minutes = None
        self.concepts, self.objectives, self.evidence = [], [], []
        self.legacy = False


def parse_map(path):
    """Return (levels: {n: title}, sections: [Section], errors: [str])."""
    levels, sections, errors = {}, [], []
    if not path.exists():
        return levels, sections, [f"{path} not found"]
    lines = path.read_text(encoding="utf-8").splitlines()
    cur_level, cur, list_field = None, None, None
    for i, raw in enumerate(lines, 1):
        h2 = re.match(r"^##\s+L(\d+)\b\s*(.*)$", raw)
        if h2:
            cur_level, cur, list_field = int(h2.group(1)), None, None
            levels[cur_level] = h2.group(2).strip()
            continue
        if re.match(r"^##\s", raw):
            cur_level, cur, list_field = None, None, None
            continue
        h3 = re.match(r"^###\s+L(\d+)-S(\d+)\b\s*(.*)$", raw)
        if h3:
            lv, num = int(h3.group(1)), int(h3.group(2))
            if cur_level is None:
                errors.append(f"line {i}: section L{lv}-S{num} is not under a '## L{lv}' heading")
            elif lv != cur_level:
                errors.append(f"line {i}: section L{lv}-S{num} is under '## L{cur_level}'")
            cur = Section(lv, num, h3.group(3), i)
            sections.append(cur)
            list_field = None
            continue
        if re.match(r"^###\s", raw):
            cur, list_field = None, None
            continue
        if cur is not None:
            fm = re.match(r"^\s{0,1}[-*]\s+([^:：]+)[:：]\s*(.*)$", raw)
            key = field_key(fm.group(1)) if fm else None
            if key:
                val = fm.group(2).strip()
                list_field = None
                if key == "depth":
                    m = re.match(r"^([A-Za-z]+)\s*(?:[—–:\-,;]\s*)?(.*)$", val)
                    cur.depth = m.group(1) if m else val
                    cur.rationale = (m.group(2).strip() if m else "") or None
                elif key == "needs":
                    if val.lower() in ("", "none", "-", "—", "无"):
                        cur.needs = []
                    else:
                        cur.needs = [x.strip() for x in re.split(r"[,，、\s]+", val) if x.strip()]
                elif key == "minutes":
                    m = re.search(r"\d+", val)
                    cur.minutes = int(m.group(0)) if m else None
                elif key == "concepts":
                    cur.concepts = [x.strip() for x in re.split(r"[,，、;；]", val) if x.strip()]
                else:
                    list_field = key
                    if val:
                        getattr(cur, "objectives" if key == "objectives" else "evidence").append(val)
                continue
            item = re.match(r"^\s{2,}[-*]\s+(.*\S)\s*$", raw)
            if item and list_field in ("objectives", "evidence"):
                getattr(cur, list_field).append(item.group(1))
                continue
            if raw.strip() and not raw.startswith(" "):
                list_field = None
        elif cur_level is not None:
            legacy = re.match(r"^\s*[-*]\s+S(\d+)\b\s*(.*)$", raw)
            if legacy:
                s = Section(cur_level, int(legacy.group(1)), legacy.group(2), i)
                s.legacy = True
                sections.append(s)
    # implicit straight-line prerequisites for legacy sections
    ordered = sorted(sections, key=lambda s: (s.level, s.num))
    prev = None
    for s in ordered:
        if s.legacy:
            s.needs = [prev.id] if prev else []
        prev = s
    return levels, ordered, errors


def find_cycle(sections):
    graph = {s.id: [n for n in (s.needs or [])] for s in sections}
    state, stack = {}, []

    def visit(node):
        state[node] = 1
        stack.append(node)
        for nxt in graph.get(node, []):
            if nxt not in graph:
                continue
            if state.get(nxt) == 1:
                return stack[stack.index(nxt):] + [nxt]
            if state.get(nxt) is None:
                found = visit(nxt)
                if found:
                    return found
        stack.pop()
        state[node] = 2
        return None

    for s in sections:
        if state.get(s.id) is None:
            c = visit(s.id)
            if c:
                return c
    return None


def check(sections, parse_errors):
    errors, warnings = list(parse_errors), []
    ids = {}
    for s in sections:
        if s.id in ids:
            errors.append(f"{s.id}: defined twice (lines {ids[s.id]} and {s.line})")
        ids[s.id] = s.line
    if not sections:
        errors.append("no sections found (expected '### L1-S1 Title' blocks under '## L1 ...' headings)")
    by_id = {s.id: s for s in sections}
    if sections and all(s.legacy for s in sections):
        warnings.append("old-style map ('- S1 title' lines): sections are treated as a straight line; "
                        "no depth, objectives or evidence to check")
    for s in sections:
        if s.legacy:
            continue
        if s.depth is None:
            errors.append(f"{s.id}: missing 'Depth:'")
        elif s.depth not in DEPTHS:
            errors.append(f"{s.id}: depth '{s.depth}' is not one of {', '.join(DEPTHS)}")
        if s.depth and (not s.rationale or len(s.rationale.split()) < 4 and len(s.rationale) < 12):
            warnings.append(f"{s.id}: depth has no real reason (write why this depth, not 'important')")
        if s.needs is None:
            errors.append(f"{s.id}: missing 'Needs:' (write 'none' if it has no prerequisite)")
        for n in s.needs or []:
            if not SEC_ID.match(n):
                errors.append(f"{s.id}: need '{n}' is not a section id like L1-S2")
            elif n == s.id:
                errors.append(f"{s.id}: needs itself")
            elif n not in by_id:
                errors.append(f"{s.id}: needs {n}, which does not exist")
            elif by_id[n].level > s.level:
                errors.append(f"{s.id}: needs {n} from a later level")
        if s.needs == [] and s.level > 1:
            warnings.append(f"{s.id}: no prerequisite in level {s.level}; check it is really independent")
        if not 2 <= len(s.objectives) <= 4:
            errors.append(f"{s.id}: {len(s.objectives)} objectives (need 2-4)")
        if not 2 <= len(s.evidence) <= 5:
            errors.append(f"{s.id}: {len(s.evidence)} evidence items (need 2-5)")
        if s.minutes is None:
            warnings.append(f"{s.id}: no 'Minutes:'")
        if not 2 <= len(s.concepts) <= 5:
            warnings.append(f"{s.id}: {len(s.concepts)} key concepts (2-5 recommended)")
        for o in s.objectives:
            low = o.lower()
            # English: only as the verb (start of the objective or right after "can"),
            # so nouns such as "I2C master" are not flagged
            hit = [w for w in VAGUE["en"]
                   if re.search(r"(^|\bcan\s+)(be\s+)?" + re.escape(w) + r"\b", low)] + \
                  [w for w in VAGUE["zh"] if w in o]
            if hit:
                warnings.append(f"{s.id}: objective uses vague '{hit[0]}': \"{o}\" — say what the learner can DO")
        for e in s.evidence:
            if any(w in e.lower() for w in NO_EVIDENCE):
                warnings.append(f"{s.id}: evidence is not observable: \"{e}\"")
    cyc = find_cycle(sections)
    if cyc:
        errors.append("prerequisite cycle: " + " -> ".join(cyc))
    return errors, warnings


# ---------- progress ----------

def frontmatter(path):
    out = {}
    if not path.exists():
        return out
    m = re.match(r"^---\s*\n(.*?)\n---", path.read_text(encoding="utf-8"), re.S)
    if m:
        for line in m.group(1).splitlines():
            km = re.match(r"^([A-Za-z_]+)\s*:\s*(.*?)\s*$", line)
            if km:
                out[km.group(1)] = km.group(2)
    return out


def parse_list(val):
    val = (val or "").strip()
    if val.startswith("[") and val.endswith("]"):
        return [x.strip().strip("'\"") for x in val[1:-1].split(",") if x.strip().strip("'\"")]
    return []


def completed_set(fm, sections):
    """Completed section ids: the `completed` list, or derived from level/section/phase."""
    if "completed" in fm:
        return set(parse_list(fm["completed"]))
    status, phase = fm.get("status", "active").strip("'\""), fm.get("phase", "learn").strip("'\"")
    try:
        level = int(fm.get("level", "1").strip("'\"") or 1)
    except ValueError:
        level = 1
    sec = fm.get("section", "1").strip("'\"")
    m = SEC_ID.match(sec)
    cur_num = int(m.group(2)) if m else (int(sec) if sec.isdigit() else 1)
    done = set()
    for s in sections:
        if status == "done" or s.level < level:
            done.add(s.id)
        elif s.level == level and (phase in ("exam", "remediate") or s.num < cur_num):
            done.add(s.id)
    return done


def current_level(fm):
    try:
        return int(fm.get("level", "1").strip("'\"") or 1)
    except ValueError:
        return 1


def ready_sections(sections, done, level):
    return [s for s in sections
            if s.id not in done and s.level == level and all(n in done for n in (s.needs or []))]


def status_of(s, done, ready_ids, current):
    if s.id in done:
        return "done"
    if s.id == current:
        return "current"
    if s.id in ready_ids:
        return "ready"
    return "locked"


def mermaid(levels, sections, done, level, current):
    ready_ids = {s.id for s in ready_sections(sections, done, level)}
    out = ["```mermaid", "flowchart TD"]
    for lv in sorted({s.level for s in sections}):
        title = levels.get(lv, "").replace('"', "'")
        out.append(f'  subgraph L{lv}["L{lv} {title}"]')
        for s in [x for x in sections if x.level == lv]:
            short = s.title if len(s.title) <= 36 else s.title[:35] + "…"
            label = f"{s.id} {short}".replace('"', "'")
            if s.depth:
                label += f"<br/><i>{s.depth}</i>"
            out.append(f'    {s.id.replace("-", "_")}["{label}"]:::{status_of(s, done, ready_ids, current)}')
        out.append("  end")
    for s in sections:
        for n in s.needs or []:
            if any(x.id == n for x in sections):
                out.append(f'  {n.replace("-", "_")} --> {s.id.replace("-", "_")}')
    out += ["  classDef done fill:#2e7d32,color:#fff,stroke:#1b5e20",
            "  classDef current fill:#f9a825,color:#000,stroke:#f57f17,stroke-width:3px",
            "  classDef ready fill:#fff8e1,color:#000,stroke:#f9a825",
            "  classDef locked fill:#eceff1,color:#607d8b,stroke:#b0bec5",
            "```"]
    return out


def load(root, topic):
    tdir = Path(root) / "Topics" / topic
    levels, sections, perr = parse_map(tdir / "Growth Map.md")
    fm = frontmatter(tdir / "Progress.md")
    return tdir, levels, sections, perr, fm


def set_frontmatter_key(path, key, value):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^(---\s*\n)(.*?)(\n---)", text, re.S)
    if not m:
        raise SystemExit(f"error: {path} has no frontmatter")
    body = m.group(2)
    line = f"{key}: {value}"
    if re.search(rf"^{key}\s*:", body, re.M):
        body = re.sub(rf"^{key}\s*:.*$", line, body, count=1, flags=re.M)
    else:
        body += "\n" + line
    path.write_text(m.group(1) + body + m.group(3) + text[m.end():], encoding="utf-8")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("check", "ready", "mermaid"):
        c = sub.add_parser(name); c.add_argument("root"); c.add_argument("topic")
    c = sub.add_parser("complete"); c.add_argument("root"); c.add_argument("topic"); c.add_argument("section")
    c = sub.add_parser("show"); c.add_argument("root"); c.add_argument("topic"); c.add_argument("section")
    a = p.parse_args(argv)
    tdir, levels, sections, perr, fm = load(a.root, a.topic)
    by_id = {s.id: s for s in sections}

    if a.cmd == "check":
        errors, warnings = check(sections, perr)
        for e in errors:
            print("ERROR  " + e)
        for w in warnings:
            print("warn   " + w)
        print(f"{len(sections)} sections, {len(errors)} errors, {len(warnings)} warnings")
        return 1 if errors else 0

    if a.cmd == "show":
        s = by_id.get(a.section)
        if not s:
            raise SystemExit(f"error: {a.section} not in the growth map")
        print(f"{s.id} {s.title}\n  depth: {s.depth} — {s.rationale}\n  needs: {', '.join(s.needs or []) or 'none'}"
              f"\n  minutes: {s.minutes}\n  key concepts: {', '.join(s.concepts)}")
        print("  objectives:\n" + "".join(f"    - {o}\n" for o in s.objectives), end="")
        print("  evidence:\n" + "".join(f"    - {e}\n" for e in s.evidence), end="")
        return 0

    done = completed_set(fm, sections)
    level = current_level(fm)

    if a.cmd == "complete":
        if a.section not in by_id:
            raise SystemExit(f"error: {a.section} not in the growth map")
        missing = [n for n in by_id[a.section].needs or [] if n not in done]
        if missing:
            print(f"warning: {a.section} still has unfinished prerequisites: {', '.join(missing)}")
        done.add(a.section)
        order = [s.id for s in sections if s.id in done] + sorted(x for x in done if x not in by_id)
        set_frontmatter_key(tdir / "Progress.md", "completed", "[" + ", ".join(order) + "]")
        print(f"{a.section} marked completed")

    if a.cmd in ("ready", "complete"):
        ready = ready_sections(sections, done, level)
        level_secs = [s for s in sections if s.level == level]
        if ready:
            print(f"ready in L{level}:")
            for s in ready:
                print(f"  {s.id} {s.title}" + (f"  [{s.depth}, ~{s.minutes} min]" if s.depth else ""))
        elif level_secs and all(s.id in done for s in level_secs):
            print(f"all L{level} sections completed: level exam is next")
        else:
            blocked = [s.id for s in level_secs if s.id not in done]
            print(f"nothing ready in L{level}; blocked: {', '.join(blocked) or '-'} (check Needs: in the map)")
        return 0

    if a.cmd == "mermaid":
        cur = fm.get("section", "").strip("'\"")
        if not SEC_ID.match(cur):
            cur = f"L{level}-S{cur}" if cur.isdigit() else ""
        print("\n".join(mermaid(levels, sections, done, level, cur)))
        return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
