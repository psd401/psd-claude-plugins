---
type: architecture
title: P223 enrollment automation skill
description: System boundary of the psd-productivity enrollment skill for the P223 monthly count. Covers the human-in-the-loop role, the portable file layout with ~/Enrollment staging and Google Drive as record, the tracking sheet as shared state, the split between n8n, browser collection and Python computation, the reference documents, and the pytest suite that CI runs.
tags: [enrollment, p223, psd-productivity, skill, n8n, google-drive, python, pytest, architecture]
verified:
  - by: openwiki/0.9.0
    at: 2026-12-21T08:01:59.203Z
sources:
  - id: openwiki-source-e63bde7e93caef957f70314b
    resource: repo://.github/workflows/psd-ci.yml
  - id: openwiki-source-3eef7193f5cb0ad0e627673e
    resource: repo://plugins/psd-productivity/agents/enrollment-validator.md
  - id: openwiki-source-ecc7d9cfc8afb052e1838f8e
    resource: repo://plugins/psd-productivity/skills/enrollment/references/machine-setup.md
  - id: openwiki-source-7c1dec925338c88de8fcee87
    resource: repo://plugins/psd-productivity/skills/enrollment/scripts/consec_abs.py
  - id: openwiki-source-93edf52082c899e015659f70
    resource: repo://plugins/psd-productivity/skills/enrollment/scripts/district_checks.py
  - id: openwiki-source-662d227b1763bc4cd10c0cd8
    resource: repo://plugins/psd-productivity/skills/enrollment/scripts/drive_layout.py
  - id: openwiki-source-987065e9fe09e35ecaebaa91
    resource: repo://plugins/psd-productivity/skills/enrollment/scripts/eds_txt.py
  - id: openwiki-source-00a2c549ea9ab432900d07e0
    resource: repo://plugins/psd-productivity/skills/enrollment/SKILL.md
  - id: openwiki-source-3fba25b12fb06492c74cf546
    resource: repo://plugins/psd-productivity/skills/enrollment/tests/test_consec_abs.py
  - id: openwiki-source-05b01c8e9bb2cab00cd821e0
    resource: repo://plugins/psd-productivity/skills/enrollment/tests/test_test_mode.py
generated: { by: "openwiki/0.9.0", at: "2026-12-21T08:01:59.203Z" }
---

# P223 enrollment automation skill

The `/enrollment` skill in the [psd-productivity](productivity-plugin.md) plugin automates the collection and computation side of Peninsula School District's monthly P223 enrollment report. This page describes the system boundary: what the skill owns, what other systems own, where state lives, and how the pieces are tested. The step-by-step monthly cycle, including the order of phases and the 20-day rule in operation, is documented in [P223 enrollment monthly cycle](../workflows/p223-enrollment-cycle.md). The operational procedure itself is the skill's [SKILL.md](../../plugins/psd-productivity/skills/enrollment/SKILL.md).

## Human-in-the-loop boundary

The skill surfaces issues, flags discrepancies and prepares files. It does not decide and does not submit. A person reviews the findings and the EDS upload file, submits to EDS, and then confirms the submission, which is the only trigger for the post-submission notification. The skill states this as its first principle, and its guards enforce it: the `eds_submitted` event is never posted from a findings step, and the skill has no code path that uploads to EDS.

Browser work is also kept with a person's session. PowerSchool logins are performed by a human, and the automation never types a password or retries a login. When a PowerSchool session expires during an attended run, the operator re-authenticates. During an unattended run, the skill alerts a human and stops with its state recorded.

## Layers and responsibilities

The monthly work is split across four layers. The boundary is deliberate: n8n holds the schedule and the notification recipients, the operator's Claude session holds the browser, Python holds the arithmetic, and Google Drive plus the tracking sheet hold the record.

```mermaid
flowchart TD
  subgraph N8N["n8n workflows, live outside the repo"]
    SCHED["Count calendar and reminders"]
    NOTIFY["Notifications webhook"]
  end
  subgraph OP["Operator Claude session"]
    BROWSER["Browser collection through Claude in Chrome"]
    GWS["gws CLI calls"]
  end
  subgraph LOCAL["Local computation, uv run scripts"]
    PY["Python scripts write _district"]
  end
  SHEET[("Tracking sheet, shared state")]
  DRIVE[("Google Drive, home of record")]
  PS["PowerSchool reports"]
  STAGE["Local staging under ~/Enrollment"]
  SCHED --> SHEET
  SHEET --> BROWSER
  PS --> BROWSER
  BROWSER --> STAGE
  STAGE --> PY
  PY --> STAGE
  STAGE --> DRIVE
  GWS --> SHEET
  NOTIFY --> SHEET
```

Caption: the split between n8n scheduling and notifications, the operator session that drives the browser, and the local Python computation. The webhook is posted by the operator session, not by n8n.

The table below states who owns each responsibility. Ownership follows the "Division of Labor" section of SKILL.md.

| Responsibility | Owner |
|---|---|
| Count-day calendar, T-1 reminders, count-day kickoff email, monthly Drive BACKUP folder creation (the skill also checks for the folder) | n8n scheduler workflow |
| PowerSchool report generation through the browser | The skill, in the operator's main session |
| FTE, validation, 20-day exclusion list, EDS file, findings document | Python scripts under `scripts/`, run with `uv run` |
| Completion email, follow-up emails, confirmation after EDS | n8n notifications workflow, triggered by webhook events |
| Progress state | Tracking sheet, written by the skill through `gws`, read by n8n and by people |
| Durable record | Google Drive |

If n8n or the tracking sheet is unreachable, the skill continues the local run and records the failure. Local computation never waits on the tracking layer.

## Portable file layout

The skill is designed to run on several machines: an office Mac mini on a schedule, the CIO's laptop, and an enrollment officer's computer. The SKILL.md portability rules are the contract that makes a run on one machine retrievable from another.

- **Skill-relative references.** Every reference document and script is addressed relative to the skill directory. Repository-relative paths are not used, because on an installed machine the plugin lives under the marketplace directory, not in a checkout.
- **Local staging.** Each month's files are staged in `~/Enrollment/P223-<Month>-<Year>/`. Reruns and test runs get their own sibling folders. `~/Desktop` is not used.
- **Google Drive is the home of record.** Local files are staging only. Every report must be uploaded to the month's Drive folder before the month counts as done, so any machine can retrieve a run. The skill also says reports are retained for four years after submission.
- **Machine setup is documented once.** A new machine follows [machine-setup](../../plugins/psd-productivity/skills/enrollment/references/machine-setup.md): Chrome with the Claude in Chrome extension, two Chrome download settings, a one-time PowerSchool login by a person, `gws` authentication, and `bun` and `uv`.

Inside a month's Drive folder, the layout is `AUTOMATION BACKUP (P223)` on the shared drive, then `<Month YYYY>`, then `Run <YYYY-MM-DD>`, then one folder per school plus `District`. Every run creates its own `Run` folder, so the original collection is never overwritten. The layout is created by `scripts/drive_layout.py`, which prints the folder IDs as JSON. The run saves that JSON to `_district/drive_layout.json` so later uploads know their target folders. With `--share`, each building contact on the tracking sheet's `Buildings` tab gets Content manager access to that school's folder only. The script runs with a person's login, because the automation account cannot share. Test runs use a separate root and never share.

## Tracking sheet as shared state

The tracking sheet is the shared state for a count. It has these tabs:

- `Calendar` holds the count dates, `ReminderDate`, and `RerunDate`. A date in `RerunDate` makes the next `daily-check` on that day run the month in rerun mode.
- `SchoolStatus` holds one row per school per month, written as each school finishes.
- `DistrictStatus` holds the phase flags per month. Some columns are written by n8n when notification events arrive: the EDS submission columns from the `eds_submitted` event, and the findings document and completion-email columns from the `collection_complete` event.
- `Buildings` holds each school's contact name and email address. The enrollment officer maintains it, and the scripts read it only to share folders and to address building follow-ups.

The skill reads and writes the sheet through the `gws` CLI with `valueInputOption=RAW`. Notification addresses are not stored in the skill, the sheet, or any committed file. Notification recipients live only in the live n8n workflow.

## n8n division of labor and notification events

The n8n workflows are the schedule and notification layer. They are not in this repository, so the skill cannot inspect them, and any change to them is made in n8n. The skill calls one webhook with an `event` field. The events that matter at the system boundary are these:

| Event | Posted by | Effect in n8n |
|---|---|---|
| `collection_complete` | A real run or rerun, after the findings Google Doc is in Drive | Sends the completion email and writes the findings link and the completion timestamp on `DistrictStatus` |
| `building_followups` | A real run or rerun, from `_district/building_followups.json` | Sends one email per school and one summary to the internal list |
| `eds_submitted` | Only after a person confirms the EDS submission | Marks the EDS and notification columns and emails the internal list |

Every command that posts to the webhook starts with the same guard: it exits when `_district/TEST_RUN` exists. The webhook URL and token are resolved from the environment, then the login Keychain, and on admin machines from the live workflow. The values are never printed and are never written to the repository. If none resolve, the skill reports the failure and hands over the payload instead of sending anything by another route.

Scheduling also has a read path into the skill. `daily-check` reads the `Calendar` tab every weekday and chooses one role for the day: a rerun, a count day, T-1 readiness, a session probe, or nothing.

## Reference documents

The skill reads its reference documents before acting. They sit in the skill's `references/` directory and are kept separate from the procedure in SKILL.md:

- `school-config.md` lists the schools, programs, report parameters and the 2026-27 count dates. Count dates are also on the tracking sheet's `Calendar` tab.
- `fte-rules.md` holds the FTE formulas by school level, the ALE rates by paired school, and the bell-schedule values.
- `report-checklist.md` lists the required reports per school level, their direct URLs, the in-page JavaScript patterns, and the page serializer that saves each rendered report as `.html`.
- `p223-process.md`, `cant-automate.md` and `machine-setup.md` cover the procedure, the items that need human judgment, and machine setup.
- `known-exclusions.csv` lists demo or test accounts that are skipped in the gap lists and in building emails.
- `BUILD-PLAN.md` records build phases.

Reference values are read by the skill and the scripts at run time. Bell schedules change yearly, and the skill is told to pull live values from PowerSchool rather than hardcode them.

## Python computation layer

Scripts under `scripts/` are the computation layer. Each one is run with `uv run` and declares its dependencies inline with PEP 723 metadata. The scripts read the month folder, write into its `_district` subfolder, and print warnings that mean a school's report must be re-run. Three runs of the scripts are part of every count:

- `split_p223.py` splits the two district-wide P223 passes (one-day window for elementary, five-day window for secondary) into one form and one audit CSV per school, and writes `p223_totals.json`. It needs `pdfplumber` and `pypdf`.
- `consec_abs.py` builds the 20-day exclusion list. It keeps only students whose absence is still open on the count day, and it compares secondary students with their scheduled classes. Its output carries a status for each entry, and only the listed statuses reach buildings. Its `WARNING` lines mean that a school's report must be re-run, not that the result can be accepted.
- `district_checks.py` runs the integrity and compliance checks over the audit CSVs, the export and the totals. It reads `consec_abs.json` and warns when a listed student is still counted in the headcount.
- `eds_txt.py` builds the EDS upload file from the PowerSchool state files and the audit CSVs. PowerSchool's own export omits TK and Open Doors fields, so the skill never uploads it directly.
- `validation_report.py`, `findings_doc.py` and `compare_runs.py` write the validation report and EDS import JSON, the findings document in Markdown and HTML, and rerun deltas.

Some supporting scripts (`fte_calculator.py`, `entry_exit_balancer.py`, `month_comparison.py`, `rs_reconciler.py`, `ale_reconciler.py`) serve the `fte`, `compare`, `rs` and `ale` commands. The standalone `enrollment_validator.py` reads CSV or Excel exports and writes a markdown report. The run's district checks are in `district_checks.py`, not in that script.

Student identity is handled consistently. Every student number the scripts write is labeled as `Student ID: <number>`. Names are never read into the output, and they are never written to the findings document, the tracking sheet or a webhook payload. The skill applies the same rule to anything it writes by hand. The rule is an exception to the district's student-data standard, approved for enrollment and recorded in the district standards repository.

## Tests and CI

The skill's tests are offline, and every fixture is invented. They are run in CI by `psd-ci.yml`, which installs `uv` and runs the enrollment suite as part of the `test-command`:

```
cd plugins/psd-productivity/skills/enrollment && uv run --with pytest --with markdown pytest -q tests/
```

The suite has two files:

- `tests/test_consec_abs.py` checks the 20-day rule with synthetic PowerSchool-shaped pages. It covers returned students, a student who misses one class, part-time students, secondary students without a readable schedule, quarter-term schedules, the semester carry into a February count, a report run with the wrong settings, and the rule that no student name reaches the output.
- `tests/test_test_mode.py` checks test mode. A real run writes the building follow-up file with only the listed students. A test run leaves no follow-up file to post and marks the findings document as a test. A stray marker alone is enough to make a run a test. `drive_layout.py --test` never shares, even with `--share`. The marker command documented in SKILL.md works on a folder that does not exist yet, and every posting command carries the guard.

What the suite does not cover matters for change planning. It does not run PowerSchool, the Claude in Chrome browser steps, `gws`, the n8n workflows, or the tracker-row rule in a test run, which is a procedural rule in SKILL.md. The repository-wide testing map in [test suites](../testing/test-suites.md) lists these exclusions with the other suites. Changes to the browser steps or to n8n must be verified against a test run in a live environment.

## Known drift and change risks

- **Running Start cap.** The `enrollment-validator` agent's reference text still gives a combined district and Running Start cap of 1.20 and says PowerSchool caps at 1.20. The skill and `district_checks.py` use the 2026-27 cap of 1.30, with a September zero rule and a high-school share of at most 1.00. When the cap rule changes, update the scripts, SKILL.md and the agent together.
- **Two validators.** `enrollment_validator.py` and `district_checks.py` overlap in purpose but take different inputs. A change to a rule must be made in the script the run actually calls.
- **Rule and documentation split.** The 20-day rule is implemented in `consec_abs.py` and explained in the workflow page. A change to the rule belongs in the script and its tests first, then in the documentation.
- **Live n8n state.** The recipient lists, the webhook token and the notification workflows are not in the repository. A change to an event name, a payload field or a guard must be made in both the skill and the live workflow, or the run will fail with a 400 response that names the missing field.

## Related pages

- [P223 enrollment monthly cycle](../workflows/p223-enrollment-cycle.md) covers the order of a count-day run, the 20-day rule in use, and the rerun and test modes.
- [psd-productivity plugin architecture](productivity-plugin.md) covers the plugin that contains the skill, its secrets handling and its agents.
- [Testing and validation map](../testing/test-suites.md) lists every runnable suite and the commands CI uses.
- [CI and automation](../operations/ci-and-automation.md) covers the CI workflow that runs the enrollment suite.
