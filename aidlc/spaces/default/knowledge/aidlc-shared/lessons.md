<!-- GENERATED from context/lessons.md by scripts/context_sync.py. Do not edit here; edit context/lessons.md and re-run the script. -->

# Lessons

> Rules learned from BMad retrospectives and closed-loop fixes. Every agent applies them.
> Format: `- L-NNN (YYYY-MM-DD, source #issue or epic): ALWAYS/NEVER <rule>. Why.`
> Promote a lesson to `aidlc/spaces/default/memory/project.md` (Mandated/Forbidden) when it
> must never be broken.

- L-001 (2026-12-24, setup): ALWAYS keep a CloudWatch alarm's name on the `aidlc-closed-loop-` prefix, or the closed loop will never see it.
