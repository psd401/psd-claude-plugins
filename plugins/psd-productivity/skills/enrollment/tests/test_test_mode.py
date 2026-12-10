"""Test mode: a test run must leave nothing for the notification steps to post and must share nothing.
Every school, student and number below is invented."""
import json
import re
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))
import drive_layout  # noqa: E402

SCHOOL = {"code": "AES", "name": "Artondale ES", "level": "ES", "validation_results": [
    {"school": "AES", "name": "Zero-FTE students included in headcount", "status": "WARN", "message": "1 student", "details": ["1000090 gr 2"]}],
    "rs_in_powerschool": 0, "rs_hc_total": 0, "rs_nonvoc_fte": 0.0, "rs_voc_fte": 0.0, "ale_hc": 0, "ale_fte": 0.0,
    "ale_marked_by_policy": False, "tk_hc": 0, "tk_fte": 0.0, "tk_fte_zero": 0, "cte_fte": 0.0, "cte_fte_7_8": 0.0,
    "cte_fte_9_12": 0.0, "tbip_k5": 0, "tbip_7_12": 0, "tbip_exited": 0, "tbip_tk": 0, "open_doors_hc": 0,
    "open_doors_nonvoc_fte": 0.0, "open_doors_voc_fte": 0.0}


def staging(tmp_path, consec=None):
    d = tmp_path / "_district"
    d.mkdir()
    (d / "validation.json").write_text(json.dumps({
        "countDate": "2026-12-01", "counts": {"checks": 1, "pass": 0, "warn": 1, "fail": 0}, "detail": {},
        "rows": [{"school": "AES", "summaryHC": 300, "p223HC": 300, "p223FTE": 298.5, "zeroFTE": 1}]}))
    (d / "schools.json").write_text(json.dumps({"schools": [SCHOOL]}))
    if consec is not None:
        (d / "consec_abs.json").write_text(json.dumps(consec))
    return d


def findings(tmp_path, *extra):
    done = subprocess.run([sys.executable, str(SCRIPTS / "findings_doc.py"), "--folder", str(tmp_path), "--date", "20261201",
                           "--month", "December 2026", "--due-date", "2026-12-14", "--run-date", "2026-12-09",
                           "--run-folder-url", "https://example.invalid/run", "--tracking-url", "https://example.invalid/sheet",
                           *extra], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return done


CONSEC = {"meta": {"warnings": ["AES: the scan included ACT, which are not absences from school; re-run it without them"]},
          "schools": {"AES": [
              {"id": "1000091", "grade": "3", "status": "current_all", "listed": True, "in_headcount": True, "note": "",
               "first": "2026-10-29", "last": "2026-12-01", "days": 20, "classes_open": ["1(A)"], "classes_scheduled": None},
              {"id": "1000092", "grade": "4", "status": "ended", "listed": False, "in_headcount": True, "note": "absence ended 10/01/2026",
               "first": "2026-09-02", "last": "2026-10-01", "days": 21, "classes_open": [], "classes_scheduled": None}]}}


def test_real_run_writes_the_followups_file_with_only_listed_students(tmp_path):
    d = staging(tmp_path, CONSEC)
    findings(tmp_path)
    data = json.loads((d / "building_followups.json").read_text())
    assert "test" not in data and not (d / "building_followups.TEST.json").exists()
    text = json.dumps(data)
    assert "1000091" in text and "1000092" not in text      # the returned student is not sent to the building
    twenty = [i for s in data["schools"] for i in s["items"] if "20+" in i["title"]][0]
    assert all(line.startswith("Student ID: ") for line in twenty["lines"])   # labeled: standard 04 rule 24, enrollment exception
    doc = (d / "December2026_Findings.md").read_text()
    assert "TEST" not in doc.splitlines()[0]
    assert "1 student(s) had a 20-day absence earlier in the year" in doc and "**Check (AES):**" in doc


def test_test_run_leaves_nothing_to_post(tmp_path):
    d = staging(tmp_path, CONSEC)
    (d / "building_followups.json").write_text("{}")         # left over from an earlier real run in the same folder
    done = findings(tmp_path, "--test")
    assert not (d / "building_followups.json").exists()
    review = json.loads((d / "building_followups.TEST.json").read_text())
    assert review["test"] is True and "building_followups.TEST.json" in done.stdout
    doc = (d / "December2026_Findings.md").read_text()
    assert doc.splitlines()[0].startswith("# TEST") and "TEST RUN" in doc and "nothing was written to the tracking sheet" in doc


def test_marker_file_alone_makes_it_a_test_run(tmp_path):
    d = staging(tmp_path)
    (d / "TEST_RUN").touch()
    findings(tmp_path)                                         # --test forgotten
    assert not (d / "building_followups.json").exists() and (d / "building_followups.TEST.json").exists()


def test_drive_layout_test_run_never_shares(monkeypatch, capsys):
    made = []
    monkeypatch.setattr(drive_layout, "ensure", lambda parent, name: made.append((parent, name)) or f"id-{len(made)}")
    monkeypatch.setattr(drive_layout, "roster", lambda: (_ for _ in ()).throw(AssertionError("roster read in a test run")))
    monkeypatch.setattr(drive_layout, "share", lambda *a: (_ for _ in ()).throw(AssertionError("shared in a test run")))
    monkeypatch.setattr(sys, "argv", ["drive_layout.py", "--month", "October 2026", "--run-date", "2026-12-10", "--test", "--share"])
    drive_layout.main()
    out = json.loads(capsys.readouterr().out)
    assert out["test"] is True and "shared" not in out
    assert made[0] == (drive_layout.ROOT, drive_layout.TEST_ROOT)
    assert made[1][1] == "October 2026 - Test 2026-12-10" and len(out["folders"]) == 18


def test_documented_marker_command_works_on_a_folder_that_does_not_exist_yet(tmp_path):
    # The guards in SKILL.md only work if the marker was written. Run the command the skill documents.
    skill = (SCRIPTS.parent / "SKILL.md").read_text()
    command = re.search(r"`(mkdir -p \"<folder>/_district\" && touch [^`]+)`", skill)
    assert command, "SKILL.md no longer documents the marker command"
    folder = tmp_path / "P223-October-2026-test-20261210"
    done = subprocess.run(["bash", "-c", command.group(1).replace("<folder>", str(folder))], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    assert (folder / "_district" / "TEST_RUN").exists()
    guards = re.findall(r'\[ -e "<month folder>/_district/TEST_RUN" \] && \{ echo "TEST RUN: notification not sent"; exit 0; \}', skill)
    assert len(guards) >= 4, "every command that posts to the notifications webhook must start with the guard"
