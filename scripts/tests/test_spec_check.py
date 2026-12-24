"""Tests for scripts/spec_check.py: the sample spec passes, broken specs fail for the right reason."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import spec_check  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]

BRD = """# BRD: Demo
## Problem Statement
Members cannot find events.
## Business Objectives
### BO-1: Book quickly
Members book without help.
Measure: median under 60 seconds over 30 days.
## Stakeholders
| Role | Who |
|---|---|
| Sponsor | Owner |
## Scope
### In scope
- Booking
### Out of scope
- Payments
## Success Metrics
- 80% of chats end in an RSVP.
## Constraints
- Budget 20 USD per month.
## Assumptions
- Members sign in.
## Risks
- Abuse, mitigated by throttling.
## Open Questions
- [x] Memory?: No.
"""

PRD = """# PRD: Demo
## Overview
A booking app.
## Users and Roles
| Role | Can |
|---|---|
| Member | Book |
## User Journeys
### J-1: Book
1. Open app.
## Functional Requirements
### FR-1: Reserve a seat
Traces to: BO-1
Priority: Must
Members reserve one seat.
Acceptance criteria:
- Given seats left, when a member reserves, then the RSVP is going.
## Non-Functional Requirements
### NFR-1: Latency
Target: p95 under 800 ms.
## AI Agent
- `search_events` (read-only): finds events.
- `manage_rsvp` (requires confirmation): books a seat.
## Out of Scope
- Payments
## Open Questions
- [x] Model?: Haiku-class.
"""


def make_spec(tmp_path: Path, brd: str = BRD, prd: str = PRD) -> Path:
    folder = tmp_path / "demo"
    folder.mkdir()
    (folder / "BRD.md").write_text(brd, encoding="utf-8")
    (folder / "PRD.md").write_text(prd, encoding="utf-8")
    return folder


def messages(rep: spec_check.Report, level: str = "error") -> str:
    return "\n".join(f.message for f in rep.findings if f.level == level)


def test_sample_spec_in_repo_is_ready():
    rep = spec_check.check_spec(ROOT / "specs" / "event-concierge")
    assert rep.errors == 0, messages(rep)
    assert rep.counts["requirements"] >= 1 and rep.counts["agent_tools"] == 2


def test_minimal_valid_spec_passes(tmp_path):
    rep = spec_check.check_spec(make_spec(tmp_path))
    assert rep.errors == 0, messages(rep)
    assert rep.warnings == 0, messages(rep, "warning")


def test_missing_prd_is_an_error(tmp_path):
    folder = make_spec(tmp_path)
    (folder / "PRD.md").unlink()
    rep = spec_check.check_spec(folder)
    assert "Missing PRD.md" in messages(rep)


def test_requirement_without_given_when_then_fails(tmp_path):
    prd = PRD.replace("- Given seats left, when a member reserves, then the RSVP is going.",
                      "- The RSVP is saved.")
    rep = spec_check.check_spec(make_spec(tmp_path, prd=prd))
    assert "FR-1 has no acceptance criterion in Given/When/Then form" in messages(rep)


def test_trace_to_unknown_objective_fails(tmp_path):
    rep = spec_check.check_spec(make_spec(tmp_path, prd=PRD.replace("Traces to: BO-1", "Traces to: BO-9")))
    assert "FR-1 traces to BO-9, which the BRD does not define" in messages(rep)
    assert "BO-1 is not covered" in messages(rep, "warning")


def test_objective_without_number_fails(tmp_path):
    brd = BRD.replace("Measure: median under 60 seconds over 30 days.", "Measure: much faster booking.")
    rep = spec_check.check_spec(make_spec(tmp_path, brd=brd))
    assert "BO-1 measure is not measurable" in messages(rep)


def test_nfr_without_numeric_target_fails(tmp_path):
    rep = spec_check.check_spec(make_spec(tmp_path, prd=PRD.replace("Target: p95 under 800 ms.", "Target: fast.")))
    assert "NFR-1 target has no number" in messages(rep)


def test_agent_tool_must_declare_side_effects(tmp_path):
    prd = PRD.replace("(requires confirmation): books a seat.", ": books a seat.")
    rep = spec_check.check_spec(make_spec(tmp_path, prd=prd))
    assert "`manage_rsvp` must say `read-only` or `requires confirmation`" in messages(rep)


@pytest.mark.parametrize("token", ["TBD", "TODO", "<owner name>"])
def test_placeholders_fail(tmp_path, token):
    rep = spec_check.check_spec(make_spec(tmp_path, brd=BRD.replace("Members cannot find events.", token)))
    assert "Placeholder" in messages(rep)


def test_template_guidance_comments_are_ignored(tmp_path):
    brd = BRD.replace("# BRD: Demo", "# BRD: Demo\n<!-- write TBD here later, see <guide> -->")
    rep = spec_check.check_spec(make_spec(tmp_path, brd=brd))
    assert rep.errors == 0, messages(rep)


def test_open_question_is_a_warning_not_an_error(tmp_path):
    brd = BRD.replace("- [x] Memory?: No.", "- [ ] Do members need memory?")
    rep = spec_check.check_spec(make_spec(tmp_path, brd=brd))
    assert rep.errors == 0
    assert "Open question still unresolved" in messages(rep, "warning")


def test_vague_word_without_number_warns(tmp_path):
    prd = PRD.replace("Members reserve one seat.", "Booking must be fast and intuitive.")
    rep = spec_check.check_spec(make_spec(tmp_path, prd=prd))
    assert "uses 'fast' without a number" in messages(rep, "warning")


def test_duplicate_requirement_ids_fail(tmp_path):
    dup = "### FR-1: Again\nTraces to: BO-1\nPriority: Must\n- Given a, when b, then c.\n"
    prd = PRD.replace("## Non-Functional Requirements", dup + "## Non-Functional Requirements")
    rep = spec_check.check_spec(make_spec(tmp_path, prd=prd))
    assert "Duplicate requirement ID FR-1" in messages(rep)


def test_main_exit_codes(tmp_path):
    good = make_spec(tmp_path)
    assert spec_check.main([str(good)]) == 0
    (good / "PRD.md").write_text("# empty\n", encoding="utf-8")
    assert spec_check.main([str(good)]) == 1
    assert spec_check.main([str(tmp_path / "missing")]) == 2
