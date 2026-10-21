"""Migrate ~/projects/journal (org yearly files, monthly and daily Markdown) into
one Markdown file per day at <dest>/YYYY/MM-MMMM/YYYY-MM-DD.md."""

import argparse
import calendar
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

Day = date
Entries = dict[Day, list[str]]

ORG_DAY = re.compile(r"^\*\* \w{2,3} (\d{1,2})/(\d{1,2})(.*)$")
ORG_MONTH = re.compile(r"^\* \S")
ORG_HEADLINE = re.compile(r"^(\*{3,}) (.*)$")
ORG_KEYWORD = re.compile(r"^(DONE|TODO|CANCELED) (.*)$")
ORG_LEADING_TAGS = re.compile(r"^((?:<[^<>\s]+> ?)+)(.*)$")
ORG_CLOSED = re.compile(r"^\s*CLOSED: \[(\d{4}-\d{2}-\d{2})")
ORG_LIST = re.compile(r"^(\s+)([-+*]|\d+[.)]) (.*)$")
MD_DAY = re.compile(r"^#{1,2} \w{2,3} (\d{1,2})/(\d{1,2})(.*)$")
TASK_LINE = re.compile(r"^\t*- \[[ x-]\] ")
CHECKBOX = {"[X]": "[x]", "[x]": "[x]", "[ ]": "[ ]", "[-]": "[-]"}
KEYWORD_BOX = {"DONE": "[x]", "TODO": "[ ]", "CANCELED": "[-]"}


def _inline(text: str) -> str:
    text = re.sub(r"\[\[([^\]]+)\]\[([^\]]+)\]\]", r"[\2](\1)", text)
    text = re.sub(r"(?<![\w~])~(\S(?:[^~]*\S)?)~(?![\w~])", r"`\1`", text)
    return re.sub(r"(?<![\w=])=(\S(?:[^=]*\S)?)=(?![\w=])", r"`\1`", text)


def _split_tags(text: str) -> tuple[list[str], str]:
    m = ORG_LEADING_TAGS.match(text)
    if not m:
        return [], text
    return re.findall(r"<([^<>\s]+)>", m.group(1)), m.group(2)


def _trim(lines: list[str]) -> list[str]:
    while lines and not lines[-1].strip():
        lines.pop()
    while lines and not lines[0].strip():
        lines.pop(0)
    return lines


def find_org_tags(text: str) -> Counter:
    found: Counter = Counter()
    for line in text.splitlines():
        m = ORG_HEADLINE.match(line)
        if not m:
            continue
        rest = m.group(2)
        k = ORG_KEYWORD.match(rest)
        tags, _ = _split_tags(k.group(2) if k else rest)
        found.update(tags)
    return found


def parse_org(text: str, year: int, tag_map: dict[str, str], orphans: list[str] | None = None) -> Entries:
    entries: Entries = {}
    day: Day | None = None
    head_level: int | None = None
    list_stack: list[int] = []
    for raw in text.expandtabs(4).splitlines():
        m = ORG_DAY.match(raw)
        if m:
            day = date(year, int(m.group(1)), int(m.group(2)))
            out = entries.setdefault(day, [])
            if m.group(3).strip():
                out.append("# " + raw[3:].strip())
            head_level, list_stack = None, []
            continue
        if ORG_MONTH.match(raw):
            day = None
            continue
        if day is None:
            if orphans is not None and raw.strip():
                orphans.append(raw)
            continue
        out = entries[day]
        h = ORG_HEADLINE.match(raw)
        if h:
            head_level, list_stack = len(h.group(1)) - 3, []
            rest = h.group(2)
            box = ""
            k = ORG_KEYWORD.match(rest)
            if k:
                box, rest = KEYWORD_BOX[k.group(1)] + " ", k.group(2)
            tags, body = _split_tags(rest)
            if tags and all(t in tag_map for t in tags):
                rest = " ".join("#" + tag_map[t] for t in tags) + " " + body
            out.append("\t" * head_level + "- " + box + _inline(rest.rstrip()))
            continue
        c = ORG_CLOSED.match(raw)
        if c:
            for i in range(len(out) - 1, -1, -1):
                if TASK_LINE.match(out[i]):
                    out[i] += " ✅ " + c.group(1)
                    break
            continue
        if not raw.strip():
            out.append("")
            continue
        base = 0 if head_level is None else head_level + 1
        li = ORG_LIST.match(raw)
        if li:
            indent = len(li.group(1))
            while list_stack and list_stack[-1] > indent:
                list_stack.pop()
            if not list_stack or list_stack[-1] < indent:
                list_stack.append(indent)
            marker = "-" if li.group(2) in "-+*" else li.group(2)
            body = li.group(3)
            for org_box, md_box in CHECKBOX.items():
                if body.startswith(org_box + " "):
                    body = md_box + body[len(org_box):]
                    break
            out.append("\t" * (base + len(list_stack) - 1) + marker + " " + _inline(body.rstrip()))
            continue
        out.append("\t" * base + _inline(raw.strip()))
    return {d: _trim(lines) for d, lines in entries.items()}


def parse_md(text: str, year: int, month: int | None, orphans: list[str] | None = None) -> Entries:
    entries: Entries = {}
    day: Day | None = None
    for raw in text.splitlines():
        m = MD_DAY.match(raw)
        if m:
            day = date(year, int(m.group(1)), int(m.group(2)))
            out = entries.setdefault(day, [])
            if m.group(3).strip():
                out.append(raw.strip())
            continue
        if day is None:
            if orphans is not None and raw.strip():
                orphans.append(raw)
            continue
        entries[day].append(raw.rstrip())
    return {d: _trim(lines) for d, lines in entries.items()}


def parse_daily_md(text: str, day: Day) -> Entries:
    lines = _trim([line.rstrip() for line in text.splitlines()])
    return {day: lines} if lines else {}


def _norm(line: str) -> str:
    return " ".join(line.split())


def merge(primary: Entries, secondary: Entries, label: str = "From org journal") -> tuple[Entries, list[Day]]:
    merged = {d: list(lines) for d, lines in primary.items()}
    added: list[Day] = []
    for d, lines in sorted(secondary.items()):
        if d not in merged:
            merged[d] = list(lines)
            continue
        seen = {_norm(line) for line in merged[d]}
        extra = [line for line in lines if _norm(line) and _norm(line) not in seen]
        if extra:
            merged[d] += ["", f"## {label}"] + extra
            added.append(d)
    return merged, added


def day_path(root: Path, day: Day) -> Path:
    return root / f"{day:%Y}" / f"{day:%m}-{calendar.month_name[day.month]}" / f"{day:%Y-%m-%d}.md"


DAILY_NAME = re.compile(r"^(\d{4})-(\d{2})-(\d{2})\.md$")
MONTH_NAMES = {name: i for i, name in enumerate(calendar.month_name) if name}


def _drop_frontmatter(lines: list[str]) -> list[str]:
    if lines and lines[0].strip() == "---" and "---" in (line.strip() for line in lines[1:]):
        end = [line.strip() for line in lines].index("---", 1)
        lines = lines[end + 1:]
    return _trim(list(lines))


def _repeated(text: str, pattern: re.Pattern, year: int, name: object) -> list[str]:
    seen = Counter(
        date(year, int(m.group(1)), int(m.group(2)))
        for m in map(pattern.match, text.splitlines()) if m)
    return [f"- `{name}`: day heading {d:%Y-%m-%d} appears more than once; combined into one file, check it"
            for d, n in sorted(seen.items()) if n > 1]


def _read(path: Path, src: Path, fixes: dict[str, dict[str, str]], report: list[str]) -> str:
    rel = str(path.relative_to(src))
    lines = path.read_text().splitlines()
    for old, new in fixes.get(rel, {}).items():
        lines = [new if line == old else line for line in lines]
        report.append(f"- `{rel}`: heading `{old}` changed to `{new}`")
    return "\n".join(lines) + "\n"


def _load(src: Path, tag_map: dict[str, str], fixes: dict[str, dict[str, str]] | None = None) -> tuple[Entries, list[str]]:
    fixes = fixes or {}
    report: list[str] = []
    daily: Entries = {}
    monthly: Entries = {}
    org: Entries = {}
    for path in sorted(src.glob("*.md")) + sorted(src.glob("[0-9][0-9][0-9][0-9]/*.md")):
        rel = path.relative_to(src)
        dm = DAILY_NAME.match(path.name)
        if dm:
            parsed = parse_daily_md(path.read_text(), date(*map(int, dm.groups())))
            if not parsed:
                report.append(f"- skipped empty: `{rel}`")
            daily.update(parsed)
        elif path.stem in MONTH_NAMES and path.parent != src:
            text = _read(path, src, fixes, report)
            year = int(path.parent.name)
            orphans: list[str] = []
            parsed = parse_md(text, year, MONTH_NAMES[path.stem], orphans)
            preamble = _drop_frontmatter(orphans)
            if preamble and parsed:
                first = min(parsed)
                parsed[first] = preamble + [""] + parsed[first]
                report.append(f"- `{rel}`: text before first day heading put at top of [[{first:%Y-%m-%d}]]")
            for d, lines in parsed.items():
                monthly.setdefault(d, []).extend(lines)
            report += _repeated(text, MD_DAY, year, rel)
        elif path.name == "2025.md":
            continue
        else:
            report.append(f"- not a journal file, handled separately: `{rel}`")
    for path in sorted(src.glob("[0-9][0-9][0-9][0-9].org")):
        text = _read(path, src, fixes, report)
        org.update(parse_org(text, int(path.stem), tag_map))
        report += _repeated(text, ORG_DAY, int(path.stem), path.name)
        unknown = sorted(set(find_org_tags(text)) - set(tag_map))
        if unknown:
            report.append(f"- `{path.name}`: tags left verbatim: {unknown}")
    primary, from_monthly = merge(daily, monthly, "From monthly journal")
    entries, from_org = merge(primary, org, "From org journal")
    for d in from_monthly:
        report.append(f"- merged monthly lines into daily note: [[{d:%Y-%m-%d}]]")
    for d in from_org:
        report.append(f"- merged org-only lines: [[{d:%Y-%m-%d}]]")
    pandoc = src / "2025" / "2025.md"
    if pandoc.exists():
        report.append("- skipped `2025/2025.md` (pandoc copy of `2025.org`)")
        for d in sorted(set(parse_md(pandoc.read_text(), 2025, None)) - set(entries)):
            report.append(f"- day only in skipped `2025/2025.md`: {d}")
    return entries, report


def cmd_tags(args: argparse.Namespace) -> int:
    total: Counter = Counter()
    for path in sorted(Path(args.src).glob("*.org")):
        total.update(find_org_tags(path.read_text()))
    for tag, n in total.most_common():
        print(f"{tag}\t{n}")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    tag_map = json.loads(Path(args.tag_map).read_text())
    fixes = json.loads(Path(args.heading_fixes).read_text()) if args.heading_fixes else {}
    entries, report = _load(Path(args.src), tag_map, fixes)
    dest = Path(args.dest)
    existing = [p for p in (day_path(dest, d) for d in entries) if p.exists()]
    if existing:
        print(f"refusing: {len(existing)} day files already exist, e.g. {existing[0]}", file=sys.stderr)
        return 1
    for d, lines in sorted(entries.items()):
        p = day_path(dest, d)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("\n".join(lines) + "\n")
    Path(args.report).write_text(
        f"# Journal migration report\n\n{len(entries)} day files written.\n\n" + "\n".join(report) + "\n")
    print(f"{len(entries)} day files written; report: {args.report}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(required=True)
    tags = sub.add_parser("tags")
    tags.add_argument("--src", required=True)
    tags.set_defaults(func=cmd_tags)
    run = sub.add_parser("run")
    for flag in ("--src", "--dest", "--tag-map", "--report"):
        run.add_argument(flag, required=True)
    run.add_argument("--heading-fixes")
    run.set_defaults(func=cmd_run)
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
