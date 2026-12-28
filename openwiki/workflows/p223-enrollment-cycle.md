---
type: workflow
title: P223 enrollment monthly cycle
description: End-to-end monthly P223 enrollment run for Peninsula School District across n8n scheduling and notifications, the PowerSchool browser collection, the Python validation and 20-day exclusion computation, Google Drive as record, the tracking sheet as shared state, and test and rerun modes. Covers the 20-day look-back rule as changed in psd-productivity 3.1.0.
tags: [enrollment, p223, powerschool, n8n, google-drive, workflow, psd-productivity]
verified:
  - by: openwiki/0.9.0
    at: 2026-12-28T08:01:37.831Z
sources:
  - id: openwiki-source-e63bde7e93caef957f70314b
    resource: repo://.github/workflows/psd-ci.yml
  - id: openwiki-source-ca6cb4b1a14fd7969dfae3ec
    resource: repo://CHANGELOG.md
  - id: openwiki-source-d1ae040955822c37aec0f356
    resource: repo://plugins/psd-productivity/.claude-plugin/plugin.json
  - id: openwiki-source-3eef7193f5cb0ad0e627673e
    resource: repo://plugins/psd-productivity/agents/enrollment-validator.md
  - id: openwiki-source-7c1dec925338c88de8fcee87
    resource: repo://plugins/psd-productivity/skills/enrollment/scripts/consec_abs.py
  - id: openwiki-source-93edf52082c899e015659f70
    resource: repo://plugins/psd-productivity/skills/enrollment/scripts/district_checks.py
  - id: openwiki-source-662d227b1763bc4cd10c0cd8
    resource: repo://plugins/psd-productivity/skills/enrollment/scripts/drive_layout.py
  - id: openwiki-source-ad1c3fbd0672b7140925112b
    resource: repo://plugins/psd-productivity/skills/enrollment/scripts/findings_doc.py
  - id: openwiki-source-00a2c549ea9ab432900d07e0
    resource: repo://plugins/psd-productivity/skills/enrollment/SKILL.md
  - id: openwiki-source-3fba25b12fb06492c74cf546
    resource: repo://plugins/psd-productivity/skills/enrollment/tests/test_consec_abs.py
  - id: openwiki-source-05b01c8e9bb2cab00cd821e0
    resource: repo://plugins/psd-productivity/skills/enrollment/tests/test_test_mode.py
generated: { by: "openwiki/0.9.0", at: "2026-12-28T08:01:37.831Z" }
---

# P223 enrollment monthly cycle

The `/enrollment` skill in the [psd-productivity](../architecture/productivity-plugin.md) plugin runs the district's monthly P223 enrollment report. A run has four layers: a schedule and notification layer in n8n, a browser collection step in PowerSchool, Python computation over the saved reports, and uploads to Google Drive with progress written to a shared tracking sheet. The skill's own [SKILL.md](../../plugins/psd-productivity/skills/enrollment/SKILL.md) is the operational procedure. This page explains how the pieces fit together and which invariants a change must keep. It does not repeat the procedure.

The skill is human-in-the-loop. It flags issues and prepares files. A person reviews the findings and submits to EDS. The skill never submits to EDS itself.

## Who owns what

| Layer | Owner | Notes |
|---|---|---|
| Count-day calendar, reminders, Drive folder creation, completion and follow-up emails | n8n workflows | Recipient lists live only in the live n8n workflow, never in the skill or the sheet |
| PowerSchool report collection | The skill, in the main Claude session, through the Claude in Chrome browser tools | Subagents cannot use the browser tools, so browser steps are never delegated |
| FTE, validation, 20-day list, EDS file, findings doc | The skill's Python scripts under `scripts/`, run with `uv run` | Tested offline, see [Tests](#tests-and-ci) |
| Durable record | Google Drive, shared drive `AUTOMATION BACKUP (P223)` | Local staging is temporary |
| Progress state | The P223 Enrollment Tracking sheet | Written by the skill through `gws`, read by n8n and by people |

The split is described in the "Division of Labor" section of SKILL.md. If n8n or the sheet is unavailable, local work continues. Local computation never waits on the tracking layer.

## Portability rules

These rules let any machine that has the plugin complete or inspect a run. Each one is stated at the top of SKILL.md ("Portability Rules").

- **Skill-relative paths only.** Every script and reference is addressed relative to the skill directory. Repo-relative paths are wrong on an installed machine, where the plugin lives under the marketplace directory.
- **Local staging at `~/Enrollment/`.** Each month uses `~/Enrollment/P223-<Month>-<Year>/`. `~/Desktop` is not used. Test and rerun runs get their own sibling folders.
- **Google Drive is the home of record.** Every report must be in the month's Drive folder before the month counts as done, so any machine can retrieve a run.
- **The tracking sheet is the shared state.** It has a `Calendar` tab (count dates, `ReminderDate`, `RerunDate`), a `SchoolStatus` tab (one row per school per month), a `DistrictStatus` tab (phase flags and notification columns), and a `Buildings` tab that the enrollment officer maintains.
- **Operator configuration only.** The skill names its operator-facing configuration. Notification addresses, the webhook URL and the token are not written into the skill, the sheet or any committed file. Resolution order for the webhook URL and token is documented in SKILL.md (environment variable, then login Keychain, then admin fallback) and in [machine-setup](../../plugins/psd-productivity/skills/enrollment/references/machine-setup.md).

## Cycle overview

The diagram shows the order of a count-day run. Phase 0 creates the Drive layout, Phase 1 runs two district-wide P223 passes, Phase 2 loops over the schools, and Phase 3 runs the scripts over the month folder.

```mermaid
sequenceDiagram
  participant N as n8n scheduler
  participant S as Tracking sheet
  participant O as Operator session
  participant P as PowerSchool browser
  participant C as Python scripts
  participant D as Google Drive
  participant W as n8n notifications
  N->>S: Calendar tab with count date and RerunDate
  O->>S: daily-check reads Calendar
  O->>P: session health probe
  O->>D: Phase 0 month and run folders
  O->>P: Phase 1 P223 district runs 1-Day and 5-Day
  P-->>O: ZIP of form, audit CSV and state file
  O->>C: split_p223 writes per-school pages and totals
  loop each school in Phase 2
    O->>P: remaining school reports
    P-->>O: saved pages to staging
    O->>D: school files to its Drive folder
    O->>S: SchoolStatus row
  end
  O->>C: consec_abs then district_checks
  C-->>O: WARNING lines for the 20-day list
  O->>C: eds_txt then validation_report then findings_doc
  O->>D: findings Google Doc in the run folder
  O->>W: collection_complete guarded by TEST_RUN marker
  W->>S: FindingsDoc and CompletionEmailSent
  O->>W: building_followups guarded
  Note over O: Human reviews and submits to EDS
  O->>W: eds_submitted after human confirmation
```

Caption: the order of one count-day run, from the calendar read through human EDS submission. The diagram shows the flow, not every report.

### Steps in order

1. **Calendar and daily check.** `/enrollment daily-check` runs each weekday, on a scheduled task on the office machine. It reads the `Calendar` tab and chooses one role for the day. A date in `RerunDate` for a month starts a rerun. A count day starts a normal run. The day before the count day (T-1) gets a session probe, a folder check and a readiness summary. Any other day gets a silent session probe. An expired PowerSchool session triggers an alert. Count days are the 9/8 Tuesday count for September and the first school day of each later month. The table is in [school-config](../../plugins/psd-productivity/skills/enrollment/references/school-config.md).
2. **Drive layout (Phase 0).** `drive_layout.py` creates or finds `<Month YYYY>/Run <date>/{school folders, District}`. Each run gets its own folder, and nothing is overwritten. Sharing a school's folder with its building is covered in [Drive and sharing](#drive-layout-and-sharing).
3. **District batch (Phase 1).** The P223 Form and Audit runs once with a 1-Day FTE window for the elementary schools and once with a 5-Day window for the middle and high schools. Each run returns a ZIP. `split_p223.py` splits the ZIPs into one form page and one audit CSV per school, and writes `_district/p223_totals.json`. The P223 must run first in every school. If it fails, the run stops.
4. **School loop (Phase 2).** The skill works through the 17 schools one at a time. Each school gets its remaining reports, saved as `.html` through the page serializer described in [report-checklist](../../plugins/psd-productivity/skills/enrollment/references/report-checklist.md). The school's files go to its Drive folder and its `SchoolStatus` row is appended. A school is finished when all its required reports are in staging. The required report list is in SKILL.md.
5. **Computation (Phase 3).** The scripts read the month folder and write into `_district/`. The order is:
   - `consec_abs.py` writes `consec_abs.json`, the 20-day list.
   - `district_checks.py` writes `validation.json` and `schools.json`. It reads `consec_abs.json` and warns per school when a listed student is still in the headcount, or when a school's report was not collected.
   - `eds_txt.py` writes the EDS upload file.
   - `validation_report.py` writes the validation report and EDS import JSON.
   - `findings_doc.py` writes the findings document in Markdown and HTML.
6. **Findings and completion.** The findings document is converted to a Google Doc in the month's Drive folder. The skill then posts `collection_complete` to the notifications webhook. n8n sends the completion email and writes `FindingsDoc` and `CompletionEmailSent` on the `DistrictStatus` row. The skill never sends email itself.
7. **Human review and EDS.** A person reviews the findings and the EDS file, submits to EDS, and confirms. Only then does the skill post `eds_submitted`. That event marks `EDSSubmitted` and `NotificationsSent`.

## The 20-day exclusion rule

The exclusion rule is applied by `consec_abs.py`. SKILL.md and the rule citations are WAC 392-121-108 and WAC 392-401-015, and the 2026-27 Enrollment Reporting Handbook section "Enrollment Exclusions".

**The look-back runs from the count day.** A student is listed only when an absence is still running on the count day. A 20-day absence that ended before the count day does not count any more. A student who came back is claimable again. The script reads the Consecutive Absence report, which lists every run of absences from the first day of school to the count day, and keeps only runs still open on the count day.

**It is an absence from school, not from one class.** A student who attends any class on a day was at school that day. Arriving late, leaving early, or missing one period for 20 days is not this exclusion. At secondary, the script compares the classes with an open run against the student's scheduled classes from the Student Schedule report. Advisory, homeroom and support periods take no attendance, so an open run there does not count as absence from school.

**Each entry gets a status.** The status decides whether the student appears on the list that goes to buildings.

| Status | Meaning | Listed |
|---|---|---|
| `current_all` | Absent from every scheduled class, or from the only class | yes |
| `current_most` | Absent from all but one scheduled class | yes |
| `current_unverified` | Still absent, but the other classes could not be checked (no schedule or an unmatched schedule) | yes |
| `term_carry` | The run stopped at a term or schedule change, so a return cannot be read yet | yes |
| `partial` | Attending other classes | no |
| `ended_recent` | Returned in the 7 days before the count day (adjustable with `--recent-days`) | no |
| `ended` | Absence ended earlier | no |

Entries that are not listed stay in the file. The findings document reports them "for the record".

**Exceptions the reports cannot show.** A written agreement with the parent lets the student be claimed for two count dates. Home or hospital instruction is also an exception. The script cannot see either one. The building answers those questions, and the building follow-up asks for them.

**Attendance codes.** The scan uses every attendance code except ten that are not absences from school: TDY, TDX, LU, LVE, LBR, OTH, P, ACT, IHS and HOS. The scan must be exactly 20 days, and its window must end on the count day. The script checks both. See [report-checklist](../../plugins/psd-productivity/skills/enrollment/references/report-checklist.md) for the code handling.

**Change in 3.1.0.** The list used to be built from the raw report. The 2.38.0 changelog entry, which is psd-productivity 3.1.0, moved the rule to the look-back from the count day and added `consec_abs.py`. The December 2026 validation dropped the number of students flagged in headcount from 26 to 11. Before this change, students who had returned or who missed only some classes appeared on the list. The changelog is at the repository root, and the version is in the plugin manifest.

**Carry at term change.** A February or March count runs across the semester change. A run that stopped at the end of semester 1 cannot show whether the student returned in semester 2. The script keeps such a student as `term_carry` for the building to confirm. The semester 2 start date for 2026-27 is `TERM2_START = 2027-02-01`, and `--term-start` overrides it. A February or March count with no known term start stops the script. A semester-1 run that ended in the 7 days before the term start is carried for a count made up to 24 weekdays after the term start. A run that stopped in a class that no longer meets (a quarter change or a schedule change) is carried as `term_carry` when fewer than 30 weekdays separate its last day from the count day. Schedules with quarter labels are not guessed at.

**Warnings.** `consec_abs.py` prints `WARNING` lines, and each one means that school's report needs a re-run. Among the conditions that produce them: the Consecutive Absence report is missing; the scan is not 20 days, or its window does not end on the count day (the school is then treated as unchecked and no student from it is listed); the scan includes a code that is not an absence from school (the students are still listed, but the report must be re-run without the code); or a secondary school has no readable Student Schedule report. The run treats every WARNING as "re-run that school's report", not as a result to accept.

## Rerun and test modes

A run can be a normal run, a rerun, or a test run. The modes differ in what they write and send, as shown below.

```mermaid
stateDiagram-v2
  [*] --> Idle
  Idle --> RealRun : count day
  Idle --> RerunRun : RerunDate matches or run month rerun
  Idle --> TestRun : run month test
  RealRun --> Collected
  RerunRun --> Collected : new Run folder and new RUN_LABEL rows
  TestRun --> Collected : TEST_RUN marker written first
  Collected --> Notified : real and rerun runs only
  Collected --> Held : test run only
  Notified --> Submitted : human confirms EDS
  Held --> [*]
  Submitted --> [*]
```

Caption: the three run modes and their end states. A rerun and a real run both send notifications. A test run holds everything.

**Rerun.** A rerun re-collects a month that was already collected, usually after corrections are entered in PowerSchool. The original run is kept as an audit record and is never overwritten. The rerun is a parallel run in its own `Run <date>` folder. Its tracker rows use a `RUN_LABEL` such as `September 2026 (run 2026-09-18)`, so the completion check counts only rows that carry the rerun's own label. The report parameters stay the same as the original run. After the rerun, `compare_runs.py` writes a table of per-school deltas. The findings document explains every changed school.

**Test.** `/enrollment run <month> test` runs a full collection that tells nobody. It differs from a real run in these ways, and in no others:

- **Marker first.** The staging folder and a `_district/TEST_RUN` marker are created before anything else. If the marker cannot be created, the test stops. Every notification command checks for this marker.
- **No email.** `collection_complete`, `building_followups` and `eds_submitted` are never posted. `findings_doc.py --test` writes the findings document with a TEST banner. It writes the follow-ups to `building_followups.TEST.json` for review, and it removes any `building_followups.json` in the folder.
- **No sharing.** `drive_layout.py --test` places folders under `Test Runs (not counts of record)` and shares nothing, even when `--share` is passed.
- **No tracker rows.** The skill is told not to write `SchoolStatus` or `DistrictStatus` rows in a test run. The completion check then uses the staging folder alone.
- **Nothing goes to EDS.** The P223 form is static, so a test of a past month shows the current overrides, not that month's values.

The tests in `tests/test_test_mode.py` check the marker and guard behaviour and the test file names. They do not exercise the tracker-row rule. It is a procedural rule in SKILL.md.

## Drive layout and sharing

`drive_layout.py` builds `AUTOMATION BACKUP (P223) / <Month YYYY> / Run <YYYY-MM-DD> / {school folders, District}` on the shared drive. The script prints the folder IDs as JSON, and the run saves them to `_district/drive_layout.json`. Those IDs are used by the uploads and by the building follow-up links.

With `--share`, each building contact on the `Buildings` tab gets Content manager access to that school's folder. The script does not send a Drive notification. Access is granted only when the sharing runs under a person's login, because the automation account cannot share. The building follow-up email carries the link instead.

## Notifications and tracker writes

Every notification goes through the n8n webhook, which is called with an `event` field. The skill uses these events:

| Event | Posted by | Effect |
|---|---|---|
| `collection_complete` | Real runs and reruns, after the findings document is in Drive | n8n sends the completion email and writes `FindingsDoc` and `CompletionEmailSent` |
| `building_followups` | Real runs and reruns, from `_district/building_followups.json` | One email per school and one summary to the internal list |
| `eds_submitted` | Only after a person confirms the EDS submission | Writes `EDSSubmitted` and `NotificationsSent` |

Every posting command starts with the same guard line: it exits when `_district/TEST_RUN` exists. Posting `eds_submitted` by mistake would mark a count as submitted, so the skill never posts it from a findings step.

Tracker writes use `gws` with `valueInputOption=RAW`. The skill never writes a student's name into a tracker row or a payload. Student numbers appear only in the labeled form `Student ID: <n>`, produced by `consec_abs.sid`. The findings document, the building follow-ups and the tracker follow the same rule. The rule is stated in SKILL.md, and the enrollment exception is recorded in the plugin's CHANGELOG.

## Failure handling

| Failure | What the run does |
|---|---|
| n8n or the tracking sheet is unreachable | The run continues and notes the failure. A notification that could not be sent leaves its column blank and hands the payload to the operator. The skill never falls back to sending email on its own. |
| A P223 step fails | The run stops and reports the error. No other report is collected. |
| Another report fails | The report is logged, skipped and retried on the next pass of the school loop. |
| A school fails entirely | The school is logged and the loop moves on. Failed schools are retried on the next pass. |
| The PowerSchool session expires (redirect to the login page) | On an attended run, the person re-authenticates and the run resumes from the current school. On an unattended run, the skill alerts a person and stops with its state recorded, so the next invocation resumes. |
| `consec_abs.py` prints a WARNING | Re-run that school's Consecutive Absence report (or its Student Schedule report). Until then, a school whose scan or window is wrong lists no students. |
| `district_checks.py` finds a listed student still in the headcount | A WARN is written for that school. |

## Tests and CI

The repository's CI workflow, `.github/workflows/psd-ci.yml`, runs on `pull_request` only, so a check does not re-run after a merge. It calls the organization's reusable psd-ci workflow, pinned to a full commit SHA, and its `test-command` includes `uv run --with pytest --with markdown pytest -q tests/` in the enrollment skill directory. The other suites in the same `test-command` cover the parentsquare and class-intercom CLIs, psd-atrium, psd-coding-system and psd-brand-guidelines. The enrollment tests use invented data only, and they are the only enrollment check in CI.

- `tests/test_consec_abs.py` covers the 20-day rule. It checks that a returned student is not listed, that a student missing only some classes is not listed, that a student still absent from every class is listed, that a carry at term change is handled, that withdrawn and unaudited students are treated correctly, and that the command-line output contains no names.
- `tests/test_test_mode.py` covers test mode. It checks that a real run writes the follow-up file, that a test run leaves nothing to post, that the marker alone makes a run a test, that `drive_layout.py --test` never shares, and that the documented marker command works and that at least four posting commands carry the guard.

Browser steps are not covered by automated tests. The collection steps run only in the main session against live PowerSchool, and they were validated by hand. The Python steps are the only part of the cycle that CI can check.

## Operational cautions

- The enrollment-validator agent description refers to Running Start caps without stating a number; an earlier 1.20 figure is no longer in the agent file. The scripts and SKILL.md enforce 1.30 for the combined district and Running Start FTE, and the 1.30 default is in `district_checks.py`. Use the skill's rules when they disagree with the agent.
- The 20-day list depends on each school's saved reports. A report that is missing or has the wrong settings changes the list, so check the WARNING lines before the findings are sent.
- Nothing in the cycle submits to EDS. The EDS file is generated for human review, and the human submission is the final step.

## Related pages

- [Productivity plugin architecture](../architecture/productivity-plugin.md): where the enrollment skill and its agent fit in the plugin.
- [MCP plugins](../integrations/mcp-plugins.md): the browser and Google Workspace integrations the run uses.
- [CI and automation](../operations/ci-and-automation.md): the CI job that runs the enrollment tests.
- [Cloud routines](../operations/cloud-routines.md): scheduled execution.
- [Test suites](../testing/test-suites.md): the wider test inventory.
- [Quickstart](../quickstart.md): first steps for working in the repository.

Skill references: [p223-process](../../plugins/psd-productivity/skills/enrollment/references/p223-process.md), [fte-rules](../../plugins/psd-productivity/skills/enrollment/references/fte-rules.md), [school-config](../../plugins/psd-productivity/skills/enrollment/references/school-config.md), [report-checklist](../../plugins/psd-productivity/skills/enrollment/references/report-checklist.md), [cant-automate](../../plugins/psd-productivity/skills/enrollment/references/cant-automate.md), [machine-setup](../../plugins/psd-productivity/skills/enrollment/references/machine-setup.md) and [BUILD-PLAN](../../plugins/psd-productivity/skills/enrollment/references/BUILD-PLAN.md).
