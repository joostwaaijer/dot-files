# Software development

Use this route for implementing or investigating code, designing changes, or reviewing an existing diff. Preserve whether the request is implementation, planning, investigation, or review-only; a team does not expand that scope.

## Establish ownership

Before repository edits, confirm the repository, selected branch/worktree, applicable instructions, and existing local changes. Preserve user-authored work. Reuse an authorized suitable checkout; use separate worktrees only when concurrent work actually requires them and the workflow permits it.

Before implementing substantial custom interaction or infrastructure, inspect relevant existing components, installed packages, prior research, and explicitly selected reference implementations. Check supported APIs and behavior differences against the task's contracts before choosing reuse or custom code. Keep this proportional; routine changes do not need a package audit.

Map the affected contracts and their owning layer before dividing implementation. Apply [parallelism.md](parallelism.md) to scheduling, write ownership, and independent review. In software work, shared manifests, lockfiles, migrations, public contracts, and integration edits need one owner.

## Keep PRs reviewable

Before assigning or starting implementation, identify the change a colleague should be able to review in one PR. Keep the code needed to understand that change together. If the task contains several independently reviewable changes, propose a split with the outcome, acceptance criteria and dependencies for each PR. Agree on the split with the user before implementing those changes and include it in the task handoff.

During implementation, compare the growing diff with the agreed PR scope. As soon as additional work falls outside it, or the change becomes too large for a colleague to review as a whole, tell the user what grew and propose where to split it. A delegated implementer raises this with the coordinator, who brings it to the user. Agree on the revised scope before adding the extra work to the same diff. Independent work within the agreed scope can continue.

## Useful specialist briefs

| Role | Task | Expected evidence |
| --- | --- | --- |
| Explorer | Trace the affected behavior and existing conventions without editing. | Exact files/symbols, owning layer, supported APIs, edge cases and unresolved choices. |
| Implementer | Complete one bounded behavior within assigned files and agreed contracts. | Changed behavior, files, checks performed, integration requirements and remaining gaps. |
| Reviewer | Independently inspect the combined current artifact against requirements and repository standards. | Concrete correctness or regression findings, locations, impact, and material verification limits. |
| Regression reviewer | Compare the exact baseline and intended change for unintended functionality or frontend-structure changes, including backend effects on existing UI consumers. | Source-backed intentional changes, affected before/after consumers, concrete unintended differences and verification gaps. |

Use existing relevant project skills when they apply. Avoid imposing a new architecture or specialist workflow on a routine change. For a review-only request, use independent review angles where useful and consolidate duplicate findings; do not add an implementation stage.

Apply the preservation-review conditions and profile routing in [agent-profiles.md](agent-profiles.md#preserve-functionality-and-frontend-structure), which links the standalone comparison method. Supply the exact baseline, intentional changes, affected contracts/consumers and authorization; a backend-only diff is not preservation evidence. This adds no visual-design approval or test authority.

For code review, include [joost-code-style-review](/Users/joostwaaijer/.codex/skills/joost-code-style-review/SKILL.md) as an additional lens alongside the existing requirements, correctness, and repository-standards review. Pass its absolute path and relevant profile branch in a distinct personal-supplement brief; do not only rerank the general bug candidates as personal style. Reuse the existing code investigation. An existing reviewer may do the pass separately, or an independent reviewer may handle it when worthwhile; no extra agent is required for every change. Keep preference-only suggestions separate and non-blocking; preserve explicit output schemas and existing verification/publication boundaries. This does not require an extra reviewer or apply a coding profile to non-code deliverables.

## Verification and integration

Carry the exact verification authorization in every handoff. If test work is not authorized, use permitted inspection, linting, formatting, static analysis, or builds as relevant, and report the material test gap. Ask for test authorization only when a required next step depends on it. A build or syntax check is not runtime acceptance.

Within the authorized verification scope, choose integration checks from concrete risks and exercise representative flows through the actual configured boundary when acceptance depends on it. Such risks can include request limits, cancellation and lifecycle timing, identity across refreshed results, private-file delivery, or narrow layouts. Package tests and coverage percentages alone do not establish those behaviors.

Review the actual combined working diff, including overlapping assumptions, contract compatibility, and preservation of existing changes. Broaden checks only for an applicable project requirement or a concrete remaining risk.

Before publication, complete the authorized local work and checks so the artifact is concrete and reviewable. Follow existing commit, push, PR, merge, and deployment boundaries. When reporting PR status, verify its live state; a merge is not deployment.

## Interactive diff walkthrough

When reporting a completed software change to the user, offer to walk through the diff together. Let the user opt in each time. The task chat makes the offer once for the combined change.

If the user accepts, compare the current change with its agreed base. Show one actual diff hunk at a time, link to the relevant file and lines, and briefly explain what changed and why.

Use fenced code blocks tagged with the file's language (for example, `php`, `vue` or `markdown`) so the chat can highlight the source. Copy the source lines verbatim, omitting Git's marker column. For a replacement, show the old and new snippets under separate labels in the user's language. For a pure addition or deletion, show just the relevant snippet and label it accordingly. Use plain text when the language is unknown.

Invite feedback on those lines. The user can reply in plain text to ask a question, request an edit, continue or stop. Keep the current hunk visible in chat and wait for their reply before advancing. When using a question control, keep the turn active until they respond.

Answer questions against the current hunk. After a requested edit within scope, refresh the diff and show the revised hunk so the user can review it before moving on.

### Apply feedback after the full walkthrough

As the user gives feedback, keep a short list of points that should guide future work. Capture the user's intent, the hunk or example that explains it, and where the rule applies. A fix specific to the current diff can be handled in that hunk. Keep proposed rule changes pending until the user has reviewed the last hunk and any requested revisions. If the walkthrough pauses, retain the list and the current position. Use the existing run state or handoff when the review spans chats.

At the end, consolidate related points using the user's latest feedback. Check each point against the current instructions and apply the smallest useful change in the source that owns the rule.

- Put project conventions in the working project's applicable instructions.
- For a Boost skill, trace the installed skill to its maintained source and follow its existing synchronization process. Keep a project-specific exception in the project when the skill is shared.
- Put feedback about how the user's agents plan, implement, coordinate or review in the relevant personal agent-team instructions or role profile.

Reuse existing guidance that already covers a point. If the feedback leaves a rule's meaning or scope unclear, ask about that point and apply the settled ones. Verify the edits and close the review with a short account of which feedback changed which file, linking to the rules and identifying anything still unresolved.
