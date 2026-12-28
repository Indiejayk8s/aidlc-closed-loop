<!-- GENERATED from context/lessons.md by scripts/context_sync.py. Do not edit here; edit context/lessons.md and re-run the script. -->

# Lessons

> Rules learned from BMad retrospectives and closed-loop fixes. Every agent applies them.
> Format: `- L-NNN (YYYY-MM-DD, source #issue or epic): ALWAYS/NEVER <rule>. Why.`
> Promote a lesson to `aidlc/spaces/default/memory/project.md` (Mandated/Forbidden) when it
> must never be broken.

- L-001 (2026-12-24, setup): ALWAYS keep a cloud alarm's name on the `aidlc-closed-loop-` prefix, or the closed loop will never see it.
- L-002 (2026-12-24, pipeline security scan): ALWAYS pin GitHub Actions to a full commit SHA with the version in a comment (`uses: owner/action@<sha> # v1.2.3`), and container images to a digest. Tags can be moved or deleted; Dependabot keeps the pins current.
- L-003 (2026-12-24, pipeline setup): NEVER assume an action has a moving major tag (`@v5`); resolve the exact release with `git ls-remote --tags` first. `actions/dependency-review-action@v5` did not exist, so that check could never run.
- L-004 (2026-12-24, pipeline setup): ALWAYS set `persist-credentials: false` on checkout unless the job must push, and gate comment-triggered workflows on `author_association` (OWNER, MEMBER, COLLABORATOR) on a public repo.
