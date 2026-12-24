#!/usr/bin/env python3
"""Readiness check for BRD/PRD specs (no AI, no network).

Every spec lives in specs/<name>/ as BRD.md and PRD.md, written from specs/_templates/.
This check runs in CI on every pull request and again at the start of /spec-build, so
AI-DLC only starts from documents that are complete, testable and traceable.

Usage:
  python3 scripts/spec_check.py                  # check every spec under specs/
  python3 scripts/spec_check.py specs/<name>     # check one spec
  python3 scripts/spec_check.py --markdown out.md --json out.json

Exit code 1 when any spec has an error. Warnings never fail the check.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPECS = ROOT / "specs"

BRD_SECTIONS = [
    "Problem Statement",
    "Business Objectives",
    "Stakeholders",
    "Scope",
    "Success Metrics",
    "Constraints",
    "Assumptions",
    "Risks",
    "Open Questions",
]
PRD_SECTIONS = [
    "Overview",
    "Users and Roles",
    "User Journeys",
    "Functional Requirements",
    "Non-Functional Requirements",
    "Out of Scope",
    "Open Questions",
]
# Words that need a number next to them to be testable (Inception rule).
VAGUE = ["fast", "quick", "easy", "simple", "user-friendly", "intuitive", "seamless",
         "robust", "scalable", "secure enough", "as needed", "etc"]
PLACEHOLDER = re.compile(r"\bTBD\b|\bTODO\b|<[A-Za-z][^<>\n]{0,40}>|\?\?\?")
GWT = re.compile(r"\bgiven\b.*\bwhen\b.*\bthen\b", re.IGNORECASE)
HAS_NUMBER = re.compile(r"\d")
OPEN_ITEM = re.compile(r"^\s*-\s*\[ \]\s*(.+)$", re.MULTILINE)


@dataclass
class Finding:
    level: str  # "error" | "warning"
    file: str
    message: str


@dataclass
class Report:
    spec: str
    findings: list[Finding] = field(default_factory=list)
    counts: dict[str, int] = field(default_factory=dict)

    def error(self, file: str, msg: str) -> None:
        self.findings.append(Finding("error", file, msg))

    def warn(self, file: str, msg: str) -> None:
        self.findings.append(Finding("warning", file, msg))

    @property
    def errors(self) -> int:
        return sum(f.level == "error" for f in self.findings)

    @property
    def warnings(self) -> int:
        return sum(f.level == "warning" for f in self.findings)


def strip_comments(text: str) -> str:
    """Drop HTML comments (template guidance) and fenced code before checking."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    return re.sub(r"```.*?```", "", text, flags=re.DOTALL)


def sections(text: str) -> dict[str, str]:
    """Map each H2 heading to its body."""
    out: dict[str, str] = {}
    parts = re.split(r"^## +(.+?)\s*$", text, flags=re.MULTILINE)
    for i in range(1, len(parts), 2):
        out[parts[i].strip()] = parts[i + 1]
    return out


def blocks(body: str, prefix: str) -> dict[str, str]:
    """Map each '### PREFIX-n: title' block to its body, in order."""
    out: dict[str, str] = {}
    parts = re.split(rf"^### +({prefix}-\d+)\b[^\n]*$", body, flags=re.MULTILINE)
    for i in range(1, len(parts), 2):
        key = parts[i]
        if key in out:
            out[key + "#dup"] = parts[i + 1]
        else:
            out[key] = parts[i + 1]
    return out


def bullets(body: str) -> list[str]:
    return [m.group(1).strip() for m in re.finditer(r"^\s*[-*]\s+(.+)$", body, re.MULTILINE)]


def check_common(rep: Report, name: str, text: str, required: list[str]) -> dict[str, str]:
    secs = sections(text)
    for s in required:
        if s not in secs:
            rep.error(name, f"Missing section `## {s}`.")
        elif not secs[s].strip():
            rep.error(name, f"Section `## {s}` is empty.")
    for m in PLACEHOLDER.finditer(text):
        line = text.count("\n", 0, m.start()) + 1
        rep.error(name, f"Placeholder `{m.group(0)}` on line {line}: replace it with a real value.")
    for item in OPEN_ITEM.findall(secs.get("Open Questions", "")):
        rep.warn(name, f"Open question still unresolved: {item}")
    return secs


def vague_lines(body: str) -> list[tuple[str, str]]:
    hits = []
    for line in body.splitlines():
        low = line.lower()
        if HAS_NUMBER.search(line) or line.strip().startswith("#"):
            continue
        for w in VAGUE:
            if re.search(rf"\b{re.escape(w)}\b", low):
                hits.append((w, line.strip()))
                break
    return hits


def check_brd(rep: Report, path: Path) -> set[str]:
    text = strip_comments(path.read_text(encoding="utf-8"))
    secs = check_common(rep, path.name, text, BRD_SECTIONS)
    objectives = blocks(secs.get("Business Objectives", ""), "BO")
    if "Business Objectives" in secs and not objectives:
        rep.error(path.name, "No objectives found: write each as `### BO-1: <title>`.")
    ids: set[str] = set()
    for key, body in objectives.items():
        if key.endswith("#dup"):
            rep.error(path.name, f"Duplicate objective ID {key[:-4]}.")
            continue
        ids.add(key)
        measure = re.search(r"^\s*Measure:\s*(.+)$", body, re.MULTILINE)
        if not measure:
            rep.error(path.name, f"{key} has no `Measure:` line.")
        elif not HAS_NUMBER.search(measure.group(1)):
            rep.error(path.name, f"{key} measure is not measurable (no number): {measure.group(1).strip()}")
    for b in bullets(secs.get("Success Metrics", "")):
        if not HAS_NUMBER.search(b):
            rep.error(path.name, f"Success metric has no number, so it cannot be tested: {b}")
    scope = secs.get("Scope", "")
    if scope and not re.search(r"^### +In scope", scope, re.MULTILINE | re.IGNORECASE):
        rep.error(path.name, "Scope needs an `### In scope` list.")
    if scope and not re.search(r"^### +Out of scope", scope, re.MULTILINE | re.IGNORECASE):
        rep.error(path.name, "Scope needs an `### Out of scope` list.")
    rep.counts["objectives"] = len(ids)
    return ids


def check_prd(rep: Report, path: Path, objectives: set[str]) -> None:
    text = strip_comments(path.read_text(encoding="utf-8"))
    secs = check_common(rep, path.name, text, PRD_SECTIONS)

    frs = blocks(secs.get("Functional Requirements", ""), "FR")
    if "Functional Requirements" in secs and not frs:
        rep.error(path.name, "No functional requirements found: write each as `### FR-1: <title>`.")
    covered: set[str] = set()
    for key, body in frs.items():
        if key.endswith("#dup"):
            rep.error(path.name, f"Duplicate requirement ID {key[:-4]}.")
            continue
        trace = re.search(r"^\s*Traces to:\s*(.+)$", body, re.MULTILINE)
        refs = set(re.findall(r"BO-\d+", trace.group(1))) if trace else set()
        if not refs:
            rep.error(path.name, f"{key} has no `Traces to: BO-n` line (every requirement needs a business reason).")
        for r in sorted(refs - objectives):
            rep.error(path.name, f"{key} traces to {r}, which the BRD does not define.")
        covered |= refs
        if not any(GWT.search(line) for line in body.splitlines()):
            rep.error(path.name, f"{key} has no acceptance criterion in Given/When/Then form.")
        if not re.search(r"^\s*Priority:\s*(Must|Should|Could)\b", body, re.MULTILINE):
            rep.warn(path.name, f"{key} has no `Priority: Must|Should|Could` line.")
        for word, line in vague_lines(body):
            rep.warn(path.name, f"{key} uses '{word}' without a number: {line}")
    for bo in sorted(objectives - covered):
        rep.warn(path.name, f"{bo} is not covered by any functional requirement.")

    nfrs = blocks(secs.get("Non-Functional Requirements", ""), "NFR")
    if "Non-Functional Requirements" in secs and not nfrs:
        rep.error(path.name, "No non-functional requirements found: write each as `### NFR-1: <title>`.")
    for key, body in nfrs.items():
        if key.endswith("#dup"):
            rep.error(path.name, f"Duplicate requirement ID {key[:-4]}.")
            continue
        target = re.search(r"^\s*Target:\s*(.+)$", body, re.MULTILINE)
        if not target:
            rep.error(path.name, f"{key} has no `Target:` line.")
        elif not HAS_NUMBER.search(target.group(1)):
            rep.error(path.name, f"{key} target has no number: {target.group(1).strip()}")

    journeys = blocks(secs.get("User Journeys", ""), "J")
    if "User Journeys" in secs and not journeys:
        rep.error(path.name, "No user journeys found: write each as `### J-1: <title>` (each becomes a Playwright test).")

    agent = secs.get("AI Agent")
    tools = 0
    if agent is not None:
        for line in agent.splitlines():
            m = re.match(r"^\s*[-*]\s+`([a-z_][a-z0-9_]*)`", line)
            if not m:
                continue
            tools += 1
            low = line.lower()
            if "read-only" not in low and "requires confirmation" not in low:
                rep.error(path.name, f"Agent tool `{m.group(1)}` must say `read-only` or `requires confirmation`.")
        if tools == 0:
            rep.error(path.name, "`## AI Agent` lists no tools: write each as - `tool_name` (read-only | requires confirmation): ...")
    rep.counts.update(requirements=len([k for k in frs if not k.endswith("#dup")]),
                      nfrs=len([k for k in nfrs if not k.endswith("#dup")]),
                      journeys=len(journeys), agent_tools=tools)


def check_spec(folder: Path) -> Report:
    rep = Report(spec=folder.name)
    brd, prd = folder / "BRD.md", folder / "PRD.md"
    objectives: set[str] = set()
    if brd.exists():
        objectives = check_brd(rep, brd)
    else:
        rep.error("BRD.md", "Missing BRD.md (copy specs/_templates/BRD.md).")
    if prd.exists():
        check_prd(rep, prd, objectives)
    else:
        rep.error("PRD.md", "Missing PRD.md (copy specs/_templates/PRD.md).")
    return rep


def find_specs(target: Path | None) -> list[Path]:
    if target is not None:
        return [target]
    if not SPECS.is_dir():
        return []
    return sorted(p for p in SPECS.iterdir() if p.is_dir() and not p.name.startswith(("_", ".")))


def to_markdown(reports: list[Report]) -> str:
    lines = ["## Spec readiness check", ""]
    if not reports:
        return "\n".join(lines + ["No specs found under `specs/`."]) + "\n"
    lines += ["| Spec | Result | Errors | Warnings | Objectives | Requirements | NFRs | Journeys | Agent tools |",
              "|---|---|---|---|---|---|---|---|---|"]
    for r in reports:
        c = r.counts
        result = "❌ not ready" if r.errors else ("⚠️ ready with warnings" if r.warnings else "✅ ready")
        lines.append(f"| `{r.spec}` | {result} | {r.errors} | {r.warnings} | {c.get('objectives', 0)} | "
                     f"{c.get('requirements', 0)} | {c.get('nfrs', 0)} | {c.get('journeys', 0)} | {c.get('agent_tools', 0)} |")
    for r in reports:
        if not r.findings:
            continue
        lines += ["", f"### `{r.spec}`", ""]
        for f in sorted(r.findings, key=lambda f: (f.level != "error", f.file)):
            icon = "❌" if f.level == "error" else "⚠️"
            lines.append(f"- {icon} **{f.file}**: {f.message}")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?", type=Path, help="one spec folder, e.g. specs/event-concierge")
    ap.add_argument("--markdown", type=Path, help="also write the report as Markdown here")
    ap.add_argument("--json", type=Path, help="also write the report as JSON here")
    args = ap.parse_args(argv)

    target = args.spec.resolve() if args.spec else None
    if target is not None and not target.is_dir():
        print(f"error: {args.spec} is not a folder", file=sys.stderr)
        return 2
    reports = [check_spec(p) for p in find_specs(target)]
    md = to_markdown(reports)
    print(md)
    if args.markdown:
        args.markdown.write_text(md, encoding="utf-8")
    if args.json:
        args.json.write_text(json.dumps([{
            "spec": r.spec, "errors": r.errors, "warnings": r.warnings, "counts": r.counts,
            "findings": [f.__dict__ for f in r.findings]} for r in reports], indent=2), encoding="utf-8")
    return 1 if any(r.errors for r in reports) else 0


if __name__ == "__main__":
    sys.exit(main())
