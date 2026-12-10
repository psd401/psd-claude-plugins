"""Tests for scripts/consec_abs.py. Every student, name and number below is invented."""
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))
import consec_abs as ca  # noqa: E402

COUNT = "20261201"
CODES = "CUT,EXC,EXDN,EXP,HMBD,ILL,INX,NON,SUS,UNV,UNX,VAC"


def consec_page(rows, codes=CODES, scan=20, end="12/01/2026"):
    """A page shaped like PowerSchool's result: header table, then one row per run of absences."""
    body = "".join(
        f"<tr><td>FAKE, STUDENT {sid}</td><td>{sid}</td><td>{grade}</td><td>{expr}</td><td>COURSE {expr}</td>"
        f"<td>{first}</td><td>{last}</td><td>{days}</td><td>{days}</td></tr>"
        for sid, grade, expr, first, last, days in rows)
    return (
        "<html><body><table><tr><td>Consecutive Absences Report</td><td>Test School</td></tr></table>"
        f"<table><tr><td>Meeting<br>Code(s): {codes},</td></tr><tr><td>Occurrences of {scan} consecutive absences of "
        f"code(s) {codes}, from 09/02/2026 to {end}</td></tr></table>"
        "<table><tr><th>Student</th><th>Student Number</th><th>Grade</th><th>Expression</th><th>Course</th>"
        f"<th>First Date</th><th>Last Date</th><th>#</th><th>A</th></tr>{body}</table></body></html>")


def schedule_page(students):
    """A page shaped like the Student Schedule matrix report: a block per student, a cell per class."""
    out = []
    for sid, sections in students.items():
        cells = "".join(f"<td>COURSE {e}<br>FAKE, TEACHER<br>Room: 1<br>{e} {t}</td>" for e, t in sections)
        out.append(f"<div>Student Name: FAKE, STUDENT {sid}<br>Student ID: {sid}<br>Grade: 8<br>"
                   f"Enrollments for current school only.</div><table><tr>{cells}</tr></table>")
    return "<html><body>" + "".join(out) + "</body></html>"


def full_day(*periods):
    """Advisory plus the given periods in both semesters, the way a middle school schedule prints."""
    return [("CA(A)", t) for t in ("S1", "S2")] + [(f"{p}(A)", t) for t in ("S1", "S2") for p in periods]


def write(folder, abbr, kind, text):
    (folder / f"{abbr}_{kind}_{COUNT}.html").write_text(text)


def by_id(result, abbr):
    return {e["id"]: e for e in result["schools"][abbr]}


def test_rows_are_read_without_student_names():
    parsed = ca.parse_consec(consec_page([("1000001", "6", "4(A)", "10/29/2026", "12/01/2026", 20)]))
    assert parsed["rows"] == [{"id": "1000001", "grade": "6", "expr": "4(A)", "first": dt.date(2026, 10, 29),
                               "last": dt.date(2026, 12, 1), "days": 20}]
    assert parsed["header"]["scanDays"] == 20 and parsed["header"]["windowEnd"] == "2026-12-01"
    assert "NON" in parsed["header"]["codes"]


def test_rows_are_read_from_plain_text_when_no_table_survives():
    text = ("Occurrences of 20 consecutive absences of code(s) EXC, from 09/02/2026 to 12/01/2026 Student Student Number "
            "Grade Expression Course First Date Last Date # A FAKE, STUDENT 1000002 7 1(A) MATH 7 10/20/2026 12/01/2026 27 27")
    assert [(r["id"], r["expr"], r["days"]) for r in ca.parse_consec(text)["rows"]] == [("1000002", "1(A)", 27)]


def test_returned_student_comes_off_the_list(tmp_path):
    write(tmp_path, "AES", "ConsecutiveAbsence", consec_page([
        ("1000010", "2", "1(A)", "09/02/2026", "10/01/2026", 21),   # back since October
        ("1000011", "3", "1(A)", "10/29/2026", "12/01/2026", 20),   # still out on the count day
        ("1000012", "4", "1(A)", "10/26/2026", "11/25/2026", 20)])) # returned the week of the count day
    got = by_id(ca.run(tmp_path, COUNT), "AES")
    assert (got["1000010"]["status"], got["1000010"]["listed"]) == ("ended", False)
    assert (got["1000011"]["status"], got["1000011"]["listed"]) == ("current_all", True)
    assert (got["1000012"]["status"], got["1000012"]["listed"]) == ("ended_recent", False)


def test_missing_one_class_is_not_a_twenty_day_absence(tmp_path):
    write(tmp_path, "KPMS", "ConsecutiveAbsence", consec_page(
        [("1000020", "6", f"{p}(A)", "10/29/2026", "12/01/2026", 20) for p in (4, 5, 6)]          # leaves at midday
        + [("1000021", "8", f"{p}(A)", "09/22/2026", "12/01/2026", 46) for p in range(1, 7)]       # absent all day
        + [("1000022", "7", f"{p}(A)", "10/29/2026", "12/01/2026", 20) for p in range(1, 6)]       # all but period 6
        + [("1000023", "8", "1(A)", "10/29/2026", "12/01/2026", 20)]))                            # arrives late
    write(tmp_path, "KPMS", "StudentSchedule", schedule_page({s: full_day(1, 2, 3, 4, 5, 6) for s in
                                                             ("1000020", "1000021", "1000022", "1000023")}))
    got = by_id(ca.run(tmp_path, COUNT), "KPMS")
    assert got["1000020"]["status"] == "partial" and not got["1000020"]["listed"]
    assert got["1000020"]["classes_not_open"] == ["1(A)", "2(A)", "3(A)"]
    assert got["1000021"]["status"] == "current_all" and got["1000021"]["listed"]   # advisory takes no attendance
    assert got["1000022"]["status"] == "current_most" and got["1000022"]["listed"]
    assert got["1000023"]["status"] == "partial"


def test_part_time_student_with_one_class_is_listed(tmp_path):
    write(tmp_path, "PHS", "ConsecutiveAbsence", consec_page([("1000030", "12", "3(A)", "10/20/2026", "12/01/2026", 27)]))
    write(tmp_path, "PHS", "StudentSchedule", schedule_page({"1000030": [("3(A)", "S1")]}))
    entry = by_id(ca.run(tmp_path, COUNT), "PHS")["1000030"]
    assert (entry["status"], entry["listed"], entry["classes_scheduled"]) == ("current_all", True, ["3(A)"])


def test_secondary_without_a_schedule_stays_listed_and_warns(tmp_path):
    write(tmp_path, "GMS", "ConsecutiveAbsence", consec_page([("1000040", "7", "1(A)", "10/29/2026", "12/01/2026", 20)]))
    result = ca.run(tmp_path, COUNT)
    assert by_id(result, "GMS")["1000040"]["status"] == "current_unverified"
    assert any(w.startswith("GMS: no readable Student Schedule") for w in result["meta"]["warnings"])


def test_schedule_page_with_no_readable_classes_is_treated_as_missing(tmp_path):
    write(tmp_path, "GMS", "ConsecutiveAbsence", consec_page([("1000042", "7", "1(A)", "10/29/2026", "12/01/2026", 20)]))
    write(tmp_path, "GMS", "StudentSchedule", "<html><body><div>Student ID: 1000042</div><div>Student ID: 1000043</div></body></html>")
    result = ca.run(tmp_path, COUNT)
    assert by_id(result, "GMS")["1000042"]["status"] == "current_unverified"
    assert any(w.startswith("GMS: no readable Student Schedule") for w in result["meta"]["warnings"])


def test_schedule_with_quarter_terms_is_not_guessed(tmp_path):
    write(tmp_path, "HBHS", "ConsecutiveAbsence", consec_page([("1000050", "11", "1(A)", "10/29/2026", "12/01/2026", 20)]))
    write(tmp_path, "HBHS", "StudentSchedule", schedule_page({"1000050": [("1(A)", "Q2"), ("2(A)", "Q2"), ("3(A)", "Q2")]}))
    assert by_id(ca.run(tmp_path, COUNT), "HBHS")["1000050"]["status"] == "current_unverified"


def test_quarter_school_keeps_a_run_that_may_only_be_a_class_ending(tmp_path):
    # Quarter 1 ended in early November: the run stops there whether or not the student came back.
    write(tmp_path, "HBHS", "ConsecutiveAbsence", consec_page([
        ("1000055", "10", "1(A)", "10/05/2026", "11/06/2026", 24),    # ended at the quarter change, 17 weekdays ago
        ("1000056", "10", "1(A)", "09/02/2026", "09/30/2026", 20)]))  # ended two months ago: quarter 2 would show it
    write(tmp_path, "HBHS", "StudentSchedule", schedule_page(
        {s: [("1(A)", "Q1"), ("1(A)", "Q2"), ("HR(A)", "26-27")] for s in ("1000055", "1000056")}))
    result = ca.run(tmp_path, COUNT)
    got = by_id(result, "HBHS")
    assert got["1000055"]["status"] == "term_carry" and got["1000055"]["listed"]
    assert got["1000056"]["status"] == "ended" and not got["1000056"]["listed"]
    assert result["meta"]["perSchool"]["HBHS"]["terms"] == "other"


def test_run_that_stopped_in_a_class_still_meeting_is_a_return(tmp_path):
    # A middle school with semester classes and a quarter rotation in period 6. Both runs stopped on the same day:
    # the period 1 class still meets, so the student came back to it.
    write(tmp_path, "Kopa", "ConsecutiveAbsence", consec_page([
        ("1000057", "6", "1(A)", "09/21/2026", "11/06/2026", 33), ("1000057", "6", "6(A)", "09/21/2026", "11/06/2026", 33),
        ("1000058", "7", "1(A)", "10/05/2026", "11/06/2026", 24)]))   # off the schedule report and not counted: withdrawn
    (tmp_path / f"Kopa_P223Audit_{COUNT}.csv").write_text("Student Number,Include In Headcount\n1000057,Y\n1000058,N\n")
    write(tmp_path, "Kopa", "StudentSchedule", schedule_page({
        "1000057": [("1(A)", "S1"), ("1(A)", "S2")] + [("6(A)", q) for q in ("Q1", "Q2", "Q3", "Q4")],
        "1000059": full_day(1, 2, 3)}))
    got = by_id(ca.run(tmp_path, COUNT), "Kopa")
    assert got["1000057"]["status"] == "ended" and not got["1000057"]["listed"]
    assert got["1000058"]["status"] == "ended" and "withdrawn" in got["1000058"]["note"]


def test_recent_end_without_a_schedule_report_stays_listed(tmp_path):
    write(tmp_path, "GMS", "ConsecutiveAbsence", consec_page([("1000041", "7", "1(A)", "10/05/2026", "11/06/2026", 24)]))
    entry = by_id(ca.run(tmp_path, COUNT), "GMS")["1000041"]
    assert entry["status"] == "term_carry" and entry["listed"] and "no schedule could be read" in entry["note"]


def test_counted_student_missing_from_the_schedule_report_is_not_called_withdrawn(tmp_path):
    # The audit still counts both students, so their absence from an incomplete schedule report proves nothing.
    write(tmp_path, "PHS", "ConsecutiveAbsence", consec_page([
        ("1000031", "12", "5(A)", "10/29/2026", "12/01/2026", 20), ("1000032", "11", "1(A)", "10/05/2026", "11/10/2026", 26)]))
    write(tmp_path, "PHS", "StudentSchedule", schedule_page({"1000033": full_day(1, 2, 3), "1000034": full_day(1, 2, 3)}))
    (tmp_path / f"PHS_P223Audit_{COUNT}.csv").write_text("Student Number,Include In Headcount\n1000031,Y\n1000032,Y\n")
    got = by_id(ca.run(tmp_path, COUNT), "PHS")
    assert got["1000031"]["status"] == "current_unverified" and got["1000031"]["listed"]
    assert got["1000032"]["status"] == "term_carry" and "withdrawn" not in got["1000032"]["note"]


def test_without_an_audit_a_student_missing_from_the_schedule_report_stays_listed(tmp_path):
    # No audit file to say whether the student is still counted: unknown is not the same as withdrawn.
    write(tmp_path, "PHS", "ConsecutiveAbsence", consec_page([
        ("1000035", "12", "5(A)", "10/29/2026", "12/01/2026", 20), ("1000036", "11", "1(A)", "10/05/2026", "11/10/2026", 26)]))
    write(tmp_path, "PHS", "StudentSchedule", schedule_page({"1000033": full_day(1, 2, 3), "1000034": full_day(1, 2, 3)}))
    got = by_id(ca.run(tmp_path, COUNT), "PHS")
    assert got["1000035"]["status"] == "current_unverified" and got["1000035"]["listed"]
    assert got["1000036"]["status"] == "term_carry" and got["1000036"]["listed"] and got["1000036"]["in_headcount"] is None


def test_student_already_outside_the_headcount_is_not_sent_to_the_building(tmp_path):
    write(tmp_path, "AES", "ConsecutiveAbsence", consec_page([
        ("1000013", "2", "1(A)", "10/29/2026", "12/01/2026", 20), ("1000014", "2", "1(A)", "10/29/2026", "12/01/2026", 20)]))
    (tmp_path / f"AES_P223Audit_{COUNT}.csv").write_text(
        "Student Number,Include In Headcount\n1000013,Y\n1000014,N\n")
    result = ca.run(tmp_path, COUNT)
    assert [e["id"] for e in ca.listed(result["schools"]["AES"])] == ["1000013"]
    assert result["meta"]["listed"] == 1 and result["meta"]["outsideHeadcount"] == 1


def test_semester_one_absence_is_carried_into_the_february_count(tmp_path):
    feb = "20270201"
    rows = [("1000060", "8", f"{p}(A)", "12/14/2026", "01/28/2027", 20) for p in range(1, 7)]   # out to semester end
    rows += [("1000061", "8", "1(A)", "10/01/2026", "11/02/2026", 22)]                           # long since back
    (tmp_path / f"KPMS_ConsecutiveAbsence_{feb}.html").write_text(consec_page(rows, end="02/01/2027"))
    (tmp_path / f"KPMS_StudentSchedule_{feb}.html").write_text(schedule_page(
        {"1000060": full_day(1, 2, 3, 4, 5, 6), "1000061": full_day(1, 2, 3, 4, 5, 6)}))
    got = by_id(ca.run(tmp_path, feb), "KPMS")
    assert got["1000060"]["status"] == "term_carry" and got["1000060"]["listed"]
    assert got["1000061"]["status"] == "ended" and not got["1000061"]["listed"]
    april = ca.classify([{"id": "1000060", "grade": "8", "expr": "1(A)", "first": dt.date(2026, 12, 14),
                          "last": dt.date(2027, 1, 28), "days": 20}], "MS", dt.date(2027, 4, 1), None, dt.date(2027, 2, 1), 7)
    assert april["status"] == "ended"   # by April semester 2 has run long enough to speak for itself


def test_a_february_count_without_a_known_term_start_stops(tmp_path):
    with pytest.raises(SystemExit):
        ca.run(tmp_path, "20280201")


def test_report_run_with_the_wrong_settings_lists_nobody(tmp_path):
    write(tmp_path, "AES", "ConsecutiveAbsence", consec_page(
        [("1000015", "2", "1(A)", "11/25/2026", "11/30/2026", 3)], codes="ACT,EXC,HOS,TDY", scan=3, end="11/30/2026"))
    result = ca.run(tmp_path, COUNT)
    warnings = " | ".join(result["meta"]["warnings"])
    assert "scanned for 3 consecutive absences" in warnings
    assert "window ends 2026-11-30" in warnings
    assert "ACT, HOS, TDY" in warnings
    assert "DES: no Consecutive Absence report" in warnings
    assert result["schools"]["AES"] == [] and "AES" in result["meta"]["missing"] and result["meta"]["listed"] == 0


def test_not_absent_code_in_the_scan_warns_but_still_lists(tmp_path):
    write(tmp_path, "AES", "ConsecutiveAbsence", consec_page(
        [("1000016", "2", "1(A)", "10/29/2026", "12/01/2026", 20)], codes="ACT,EXC,IHS"))
    result = ca.run(tmp_path, COUNT)
    assert by_id(result, "AES")["1000016"]["listed"]
    assert any("AES: the scan included ACT, IHS" in w for w in result["meta"]["warnings"])


def test_open_run_only_in_advisory_is_not_a_twenty_day_absence(tmp_path):
    write(tmp_path, "KPMS", "ConsecutiveAbsence", consec_page([("1000024", "8", "CA(A)", "10/29/2026", "12/01/2026", 20)]))
    write(tmp_path, "KPMS", "StudentSchedule", schedule_page({"1000024": [("CA(A)", "S1"), ("1(A)", "S1")]}))
    entry = by_id(ca.run(tmp_path, COUNT), "KPMS")["1000024"]
    assert entry["status"] == "partial" and not entry["listed"]


def test_command_line_writes_the_file_and_no_names(tmp_path):
    write(tmp_path, "AES", "ConsecutiveAbsence", consec_page([("1000070", "1", "1(A)", "10/29/2026", "12/01/2026", 20)]))
    done = subprocess.run([sys.executable, str(SCRIPTS / "consec_abs.py"), "--folder", str(tmp_path), "--date", COUNT],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    written = (tmp_path / "_district" / "consec_abs.json").read_text()
    assert "FAKE" not in written and "FAKE" not in done.stdout
    data = json.loads(written)
    assert data["meta"]["listed"] == 1 and data["schools"]["AES"][0]["id"] == "1000070"


def test_every_line_labels_the_student_number():
    listed = {"id": "1000081", "grade": "8", "status": "current_all", "first": "2026-10-29", "days": 20, "note": "absent from all 6 scheduled classes"}
    carried = {"id": "1000082", "grade": "9", "status": "term_carry", "note": "absent 24 class days through 11/06/2026"}
    assert ca.line(listed).startswith("Student ID: 1000081 (gr 8) — absent since 10/29/2026")
    assert ca.line(carried).startswith("Student ID: 1000082 (gr 9) — ")


def test_files_written_by_hand_before_the_script_still_load(tmp_path):
    (tmp_path / "consec_abs.json").write_text(json.dumps(
        {"AES": [{"id": "1000080", "grade": "2", "first": "09/02/2026", "last": "10/01/2026", "days": 21}]}))
    schools, meta = ca.load(tmp_path)
    assert meta == {} and ca.listed(schools["AES"])[0]["id"] == "1000080"
