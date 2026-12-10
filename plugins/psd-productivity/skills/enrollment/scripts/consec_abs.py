# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Classify each school's Consecutive Absence report against the 20-day enrollment exclusion.

Usage:
  uv run consec_abs.py --folder ~/Enrollment/P223-December-2026 --date 20261201 [--term-start 2027-02-01]

Reads  <folder>/<ABBR>_ConsecutiveAbsence_<date>.html  all 17 schools, saved by the page serializer
       <folder>/<ABBR>_StudentSchedule_<date>.html     7 secondary schools; without it a secondary student
                                                       cannot be told apart from one who misses one class
Writes <folder>/_district/consec_abs.json              {"meta": {...}, "schools": {ABBR: [student, ...]}}

The rule (WAC 392-121-108(1); 2026-27 Enrollment Reporting Handbook, "Enrollment Exclusions"; WAC 392-401-015):
  - A student is excluded on a count day when they have missed 20 consecutive school days up to that count
    day, and stays excluded only until attendance is resumed. So the test is a look-back FROM the count day:
    a 20-day absence that ended before the count day does not matter any more.
  - The absence is from school, not from one class. A student who attends any class on a day was at school,
    so arriving late, leaving early or skipping the same period for 20 days is not this exclusion. A
    part-time student who misses every class they have for 20 days is.
  - Two exceptions the reports cannot show: a written agreement with the parent (the student may be claimed
    for two count dates) and home/hospital instruction. The building answers those.

PowerSchool's report is by class section, one row per run of absences, and it lists every run in the window
(first day of school to the count day). This script keeps a student only when a run is still open on the
count day, and at secondary compares the classes with an open run against the student's schedule.

Student names are never read into the output: only student numbers, grades, dates and class periods.
"""
import argparse
import csv
import datetime as dt
import html as htmllib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

LEVEL = {"AES": "ES", "DES": "ES", "EES": "ES", "HHES": "ES", "MCES": "ES", "PIE": "ES", "PES": "ES", "SWES": "ES",
         "VES": "ES", "VOY": "ES", "GMS": "MS", "HRMS": "MS", "KPMS": "MS", "Kopa": "MS", "GHHS": "HS", "PHS": "HS",
         "HBHS": "HS"}
# Codes that do not mean "absent from school" and must not be in the scan (report-checklist.md, Report 5):
# partial-day codes, the present code, school activities, in-house suspension, home/hospital instruction.
NOT_ABSENT_CODES = {"TDY", "TDX", "LU", "LVE", "LBR", "OTH", "P", "ACT", "IHS", "HOS"}
SCAN_DAYS = 20
# First student day of the second semester, by school year. A section's run of absences cannot span the
# semester change, so for the two counts after it (see carry_window) semester-1 runs are carried forward.
# Source: references/school-config.md count-date table (2027-01-29 is the staff semester-break day).
TERM2_START = {"2026-27": "2027-02-01"}
# A run that stopped in a class that no longer meets (quarter change, schedule change) says nothing about
# whether the student came back. If it stopped fewer than this many weekdays before the count day, a new class
# cannot have built its own 20-day run yet, so the student stays listed for the building to confirm.
CARRY_WEEKDAYS = 30
LISTED = {"current_all", "current_most", "current_unverified", "term_carry"}
DATE = re.compile(r"\d{1,2}/\d{1,2}/\d{4}")
STUDENT_NO = re.compile(r"\d{5,9}")
EXPR = r"[0-9A-Za-z]{1,6}(?:-[0-9A-Za-z]{1,6})?\([A-Za-z0-9,\-]{1,12}\)"
SECTION = re.compile(rf"(?<![\w(])({EXPR}(?:[ \t]+{EXPR})*)[ \t]+(\S{{1,12}})")


class _Rows(HTMLParser):
    """Collects the text of every table row as a list of cells (innermost rows of nested tables)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows, self._row, self._cell = [], None, None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell = []
        elif tag == "br" and self._cell is not None:
            self._cell.append(" ")

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._cell is not None and self._row is not None:
            self._row.append(re.sub(r"\s+", " ", "".join(self._cell)).strip())
            self._cell = None
        elif tag == "tr" and self._row is not None:
            self.rows.append(self._row)
            self._row = None

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data)


def flatten(doc: str) -> str:
    """HTML (or plain text) to text with one line per block, so 'COURSE<br>Room: 1<br>4(A) S1' stays split."""
    doc = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", doc)
    doc = re.sub(r"(?i)<br\s*/?>|</(p|div|td|th|tr|li|h\d|table)>", "\n", doc)
    doc = re.sub(r"<[^>]+>", " ", doc)
    return htmllib.unescape(doc).replace("\u00a0", " ")


def mdy(s: str) -> dt.date:
    m, d, y = (int(x) for x in s.split("/"))
    return dt.date(y, m, d)


def norm_expr(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("\u00a0", " ")).strip().upper()


def parse_consec(doc: str) -> dict:
    """One Consecutive Absence result page -> {'header': {...}, 'rows': [{id, grade, expr, first, last, days}]}."""
    text = re.sub(r"\s+", " ", flatten(doc))
    codes = re.search(r"Code\(s\):\s*([A-Z0-9, ]+)", text)
    scan = re.search(r"Occurrences of (\d+) consecutive", text)
    window = re.search(rf"from ({DATE.pattern}) to ({DATE.pattern})", text)
    header = {
        "codes": sorted({c.strip() for c in codes.group(1).split(",") if c.strip()}) if codes else [],
        "scanDays": int(scan.group(1)) if scan else None,
        "windowStart": mdy(window.group(1)).isoformat() if window else None,
        "windowEnd": mdy(window.group(2)).isoformat() if window else None,
        "isReport": bool(scan or "Consecutive Absences" in text),
    }
    parser = _Rows()
    parser.feed(doc)
    rows, col = [], None
    for cells in parser.rows:
        low = [c.lower() for c in cells]
        if "student number" in low and "last date" in low:
            col = {k: low.index(k) for k in ("student number", "grade", "expression", "first date", "last date", "#") if k in low}
            continue
        row = _row_by_header(cells, col) if col else None
        row = row or _row_by_position(cells)
        if row:
            rows.append(row)
    if not rows and "Last Date" in text:  # no table markup survived: read the flattened text
        tail = text.split("Last Date", 1)[1]
        for m in re.finditer(rf"\b(\d{{7}})\s+(\S+)\s+({EXPR}(?: {EXPR})*)\s.*?({DATE.pattern})\s+({DATE.pattern})\s+(\d+)", tail):
            rows.append({"id": m.group(1), "grade": m.group(2), "expr": norm_expr(m.group(3)),
                         "first": mdy(m.group(4)), "last": mdy(m.group(5)), "days": int(m.group(6))})
    return {"header": header, "rows": rows}


def _row_by_header(cells, col):
    need = ("student number", "first date", "last date", "#")
    if any(k not in col for k in need) or len(cells) <= max(col.values()):
        return None
    sid, first, last, n = (cells[col[k]] for k in need)
    if not (STUDENT_NO.fullmatch(sid) and DATE.fullmatch(first) and DATE.fullmatch(last) and n.isdigit()):
        return None
    return {"id": sid, "grade": cells[col["grade"]] if "grade" in col else "",
            "expr": norm_expr(cells[col["expression"]]) if "expression" in col else "",
            "first": mdy(first), "last": mdy(last), "days": int(n)}


def _row_by_position(cells):
    """Fallback when the header row is missing: <id> <grade> <expression> ... <first> <last> <days>."""
    for i, c in enumerate(cells):
        if not re.fullmatch(r"\d{7}", c):
            continue
        dates = [j for j in range(i + 1, len(cells)) if DATE.fullmatch(cells[j])]
        if len(dates) >= 2 and dates[1] + 1 < len(cells) and cells[dates[1] + 1].isdigit():
            return {"id": c, "grade": cells[i + 1] if i + 1 < dates[0] else "",
                    "expr": norm_expr(cells[i + 2]) if i + 2 < dates[0] else "",
                    "first": mdy(cells[dates[0]]), "last": mdy(cells[dates[1]]), "days": int(cells[dates[1] + 1])}
    return None


def parse_schedule(doc: str) -> dict:
    """Student Schedule (matrix) report -> {student number: [(expression, term label), ...]}."""
    text = flatten(doc)
    marks = list(re.finditer(r"Student ID:\s*(\d{5,9})", text))
    out = {}
    for i, m in enumerate(marks):
        block = text[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(text)]
        out.setdefault(m.group(1), [])
        for s in SECTION.finditer(block):
            item = (norm_expr(s.group(1)), s.group(2).upper())
            if item not in out[m.group(1)]:
                out[m.group(1)].append(item)
    return out


def term_kind(label: str, count: dt.date) -> str:
    """'active' (meets on the count day), 'inactive', or 'unknown' (quarters, trimesters, anything else)."""
    if re.fullmatch(r"\d{2}-\d{2}", label):
        return "active"
    if label in ("S1", "S2"):
        current = "S1" if count.month in (9, 10, 11, 12, 1) else "S2"
        return "active" if label == current else "inactive"
    return "unknown"


def weekdays_between(a: dt.date, b: dt.date) -> int:
    """Weekdays from a to b inclusive: an upper bound on school days."""
    return sum(1 for n in range((b - a).days + 1) if (a + dt.timedelta(n)).weekday() < 5)


def school_year(count: dt.date) -> str:
    start = count.year if count.month >= 8 else count.year - 1
    return f"{start}-{str(start + 1)[2:]}"


def classify(rows, level, count, schedule, term_start, recent_days, has_schedule_report=None):
    """Rows of one student at one school -> the entry written to consec_abs.json.

    schedule             the student's [(expression, term label)] from the Student Schedule report, or None
    has_schedule_report  the school's schedule report was read (so schedule=None means the student is not on it)
    """
    if has_schedule_report is None:
        has_schedule_report = schedule is not None
    secondary = level != "ES"
    carry = bool(term_start) and count >= term_start and weekdays_between(term_start, count) < SCAN_DAYS + 4
    open_rows = [r for r in rows if r["last"] == count]
    latest = max(rows, key=lambda r: (r["last"], r["days"]))
    entry = {"id": rows[0]["id"], "grade": next((r["grade"] for r in rows if r["grade"]), ""),
             "classes_listed": len({r["expr"] for r in rows}), "classes_scheduled": None, "classes_not_open": []}

    def labels(expr):
        return [t for e, t in (schedule or []) if e == expr]

    if not open_rows:
        last = latest["last"]
        entry.update(first=latest["first"].isoformat(), last=last.isoformat(), days=latest["days"], classes_open=[])
        returned = (f"last absent {last:%m/%d/%Y}; attendance resumed before the count day", "ended_recent") \
            if (count - last).days <= recent_days else (f"absence ended {last:%m/%d/%Y}", "ended")
        unclear = weekdays_between(last + dt.timedelta(days=1), count) < CARRY_WEEKDAYS
        # the run stopped in a class that still meets on the count day: the student came back to it
        back_in_class = any(term_kind(t, count) == "active" for r in rows if r["last"] == last for t in labels(r["expr"]))
        if not secondary:
            entry.update(note=returned[0], status=returned[1])
        elif carry and term_start - dt.timedelta(days=7) <= last < term_start:
            entry.update(status="term_carry", note=(
                f"absent {latest['days']} class days through the end of semester 1 ({last:%m/%d/%Y}); semester 2 attendance "
                "cannot be read from this report yet, so confirm whether the student has returned"))
        elif has_schedule_report and schedule is None:
            entry.update(status="ended", note=f"absence ended {last:%m/%d/%Y}; not on the count-day Student Schedule report (withdrawn)")
        elif back_in_class or not unclear:
            entry.update(note=returned[0], status=returned[1])
        else:
            why = ("no schedule could be read for the student" if not has_schedule_report
                   else "that class has since ended or changed (quarter change or new schedule)")
            entry.update(status="term_carry", note=(
                f"absent {latest['days']} class days through {last:%m/%d/%Y}; {why}, so attendance since then cannot be "
                "read from this report: confirm whether the student has returned"))
        entry["listed"] = entry["status"] in LISTED
        return entry

    open_exprs = {r["expr"] for r in open_rows}
    entry.update(first=min(r["first"] for r in open_rows).isoformat(), last=count.isoformat(),
                 days=max(r["days"] for r in open_rows), classes_open=sorted(open_exprs))
    if not secondary and schedule is None:
        # elementary attendance is one section a day, so an open run is the whole day
        if len(open_rows) == len(rows):
            entry.update(status="current_all", note="")
        else:
            entry.update(status="current_unverified", note="another class section shows an absence that ended earlier")
    elif schedule is None:
        entry.update(status="current_unverified", note=(
            "not on the count-day Student Schedule report, so the other classes were not checked" if has_schedule_report
            else "no schedule could be read for the student, so the other classes were not checked"))
    else:
        # Classes that meet on the count day, numbered periods only: advisory, homeroom and support periods
        # take no period attendance. Classes on terms this script cannot date (quarters) are left out, which
        # can only make a student more likely to be listed.
        active = {e for e, t in schedule if term_kind(t, count) == "active"}
        numbered = {e for e in active if e[:1].isdigit()} or active
        entry["classes_scheduled"] = sorted(numbered)
        if carry:
            entry.update(status="current_unverified", note="semester 2 has not run 20 class days, so the other classes cannot be checked yet")
        elif not numbered or not open_exprs <= {e for e, _ in schedule}:
            entry.update(status="current_unverified", note="the schedule could not be matched to the report's classes, so the other classes were not checked")
        else:
            not_open = sorted(numbered - open_exprs)
            entry["classes_not_open"] = not_open
            k, n = len(numbered & open_exprs), len(numbered)
            if k == 0:
                # the only open run is in advisory, homeroom or support: every numbered class shows attendance
                entry.update(status="partial", note=f"no 20-day absence in any of the {n} scheduled classes; the open run is in a period that takes no class attendance")
            elif not not_open:
                entry.update(status="current_all", note=f"absent from all {n} scheduled classes" if n > 1 else "absent from the only scheduled class")
            elif len(not_open) == 1:
                entry.update(status="current_most", note=(
                    f"absent from {k} of {n} scheduled classes; period {not_open[0]} shows no 20-day absence, so confirm the student has not attended it"))
            else:
                entry.update(status="partial", note=f"absent from {k} of {n} scheduled classes and attending the others (periods {', '.join(not_open)})")
    entry["listed"] = entry["status"] in LISTED
    return entry


def headcount_ids(audit_csv: Path):
    """Student numbers the P223 audit counts in the headcount, or None when the school's audit is not there."""
    if not audit_csv.exists():
        return None
    with open(audit_csv, newline="", encoding="utf-8-sig") as fh:
        return {(r.get("Student Number") or "").strip() for r in csv.DictReader(fh)
                if (r.get("Include In Headcount") or "").strip().lower() in ("y", "yes", "1", "true")}


def load(district_dir) -> tuple[dict, dict]:
    """(schools, meta) from _district/consec_abs.json. Files written by hand before this script existed are a
    plain {ABBR: [entries]} map with no status: every entry in them counts as listed."""
    p = Path(district_dir) / "consec_abs.json"
    if not p.exists():
        return {}, {}
    data = json.loads(p.read_text())
    if isinstance(data.get("schools"), dict):
        return data["schools"], data.get("meta", {})
    return {k: v for k, v in data.items() if isinstance(v, list)}, {}


def listed(entries) -> list:
    """Students who meet the 20-day rule on the count day and are still counted (or whose count is unknown)."""
    return [x for x in entries if x.get("listed", True) and x.get("in_headcount") is not False]


def sid(number) -> str:
    """A student number as every list, email and document in the run writes it. Security standard 04 rule 24
    lets the enrollment run carry student ID numbers to building contacts and the business office only when
    labeled as what they are, and never with a name (enrollment exception, CIO ruling 2026-12-10)."""
    return f"Student ID: {number}"


def show_date(s: str) -> str:
    """2026-10-29 -> 10/29/2026 (dates in files written before this script are already m/d/y)."""
    try:
        return dt.date.fromisoformat(s).strftime("%m/%d/%Y")
    except (TypeError, ValueError):
        return s or ""


def line(x: dict) -> str:
    """One student as a line for the checks, the findings doc and the building follow-up. No names."""
    if x.get("status") == "term_carry":
        return f"{sid(x['id'])} (gr {x['grade']}) — {x['note']}"
    note = f"; {x['note']}" if x.get("note") else ""
    return f"{sid(x['id'])} (gr {x['grade']}) — absent since {show_date(x['first'])}, {x['days']} class days through the count day{note}"


def run(folder: Path, date: str, term_start=None, recent_days=7) -> dict:
    count = dt.date(int(date[:4]), int(date[4:6]), int(date[6:]))
    if term_start is None and TERM2_START.get(school_year(count)):
        term_start = dt.date.fromisoformat(TERM2_START[school_year(count)])
    if term_start is None and count.month in (2, 3):
        sys.exit("consec_abs.py: a February or March count needs --term-start <first student day of semester 2> "
                 "(PowerSchool > School > Years & Terms); add it to TERM2_START for the school year too.")
    schools, per_school, warnings = {}, {}, []
    for abbr, level in LEVEL.items():
        src = folder / f"{abbr}_ConsecutiveAbsence_{date}.html"
        info = {"found": src.exists(), "schedule": False}
        per_school[abbr] = info
        if not src.exists():
            warnings.append(f"{abbr}: no Consecutive Absence report in the folder, so this school was not checked")
            continue
        parsed = parse_consec(src.read_text(encoding="utf-8", errors="replace"))
        h = parsed["header"]
        info.update(codes=h["codes"], scanDays=h["scanDays"], windowEnd=h["windowEnd"], rows=len(parsed["rows"]))
        if not h["isReport"]:
            warnings.append(f"{abbr}: the saved page is not a Consecutive Absence report, so this school was not checked")
            info["found"] = False
            continue
        bad = sorted(NOT_ABSENT_CODES & set(h["codes"]))
        if bad:
            warnings.append(f"{abbr}: the scan included {', '.join(bad)}, which are not absences from school; re-run it without them")
        unusable = []
        if h["scanDays"] != SCAN_DAYS:
            unusable.append(f"the report scanned for {h['scanDays']} consecutive absences, not {SCAN_DAYS}")
        if h["windowEnd"] and h["windowEnd"] != count.isoformat():
            unusable.append(f"the report window ends {h['windowEnd']}, not the count day {count.isoformat()}")
        if unusable:
            # a list built from the wrong scan would send buildings the wrong students: treat the school as unchecked
            warnings.append(f"{abbr}: {' and '.join(unusable)}; re-run it. No student from this school is listed until then")
            info["found"] = False
            schools[abbr] = []
            continue
        sched_all = None
        sched_src = folder / f"{abbr}_StudentSchedule_{date}.html"
        if level != "ES" and sched_src.exists():
            sched_all = parse_schedule(sched_src.read_text(encoding="utf-8", errors="replace"))
            info["schedule"] = bool(sched_all)
        if sched_all and sum(1 for v in sched_all.values() if v) * 2 < len(sched_all):
            sched_all = None  # student blocks found but no classes in most of them: the layout was not understood
            info["schedule"] = False
        if level != "ES" and not sched_all and parsed["rows"]:
            warnings.append(f"{abbr}: no readable Student Schedule report, so students absent from only some classes could not be separated")
        by_student = {}
        for r in parsed["rows"]:
            by_student.setdefault(r["id"], []).append(r)
        info["terms"] = "other" if any(term_kind(t, count) == "unknown" for secs in (sched_all or {}).values() for _, t in secs) else "semester"
        in_hc = headcount_ids(folder / f"{abbr}_P223Audit_{date}.csv")
        entries = []
        for sid, rows in by_student.items():
            sched = (sched_all or {}).get(sid)
            counted = None if in_hc is None else sid in in_hc
            # Missing from the schedule report means withdrawn only when the audit says the student is not
            # counted. If the audit counts them, or there is no audit to ask, their schedule is treated as
            # unread, not as proof of leaving.
            on_report = bool(sched_all) and not (sched is None and counted is not False)
            e = classify(rows, level, count, sched, term_start, recent_days, on_report)
            e["in_headcount"] = counted
            entries.append(e)
        schools[abbr] = sorted(entries, key=lambda e: (not e["listed"], e["status"], e["id"]))
    counts = {}
    for entries in schools.values():
        for e in entries:
            counts[e["status"]] = counts.get(e["status"], 0) + 1
    meta = {"countDate": count.isoformat(), "termStart": term_start.isoformat() if term_start else None,
            "scanDays": SCAN_DAYS, "notAbsentCodes": sorted(NOT_ABSENT_CODES), "perSchool": per_school,
            "missing": [a for a, i in per_school.items() if not i["found"]], "warnings": warnings, "counts": counts,
            "listed": sum(len(listed(v)) for v in schools.values()),
            "outsideHeadcount": sum(1 for v in schools.values() for e in v if e["listed"] and e["in_headcount"] is False)}
    return {"meta": meta, "schools": schools}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--folder", required=True, help="the run's staging folder")
    ap.add_argument("--date", required=True, help="count date, YYYYMMDD")
    ap.add_argument("--term-start", help="first student day of semester 2, YYYY-MM-DD (default: TERM2_START for the school year)")
    ap.add_argument("--recent-days", type=int, default=7, help="calendar days before the count day that count as a recent return")
    a = ap.parse_args()
    folder = Path(a.folder).expanduser()
    out = run(folder, a.date, dt.date.fromisoformat(a.term_start) if a.term_start else None, a.recent_days)
    dest = folder / "_district"
    dest.mkdir(exist_ok=True)
    (dest / "consec_abs.json").write_text(json.dumps(out, indent=1))
    m = out["meta"]
    print(f"consec_abs.json: {m['listed']} student(s) listed for the 20-day rule; by status {json.dumps(m['counts'], sort_keys=True)}")
    for abbr, entries in out["schools"].items():
        if entries:
            print(f"  {abbr}: " + "; ".join(f"{sid(e['id'])} {e['status']}" for e in entries))
    for w in m["warnings"]:
        print("  WARNING", w)
    if len(m["missing"]) == len(LEVEL):
        sys.exit("consec_abs.py: no Consecutive Absence reports were found in the folder")


if __name__ == "__main__":
    main()
