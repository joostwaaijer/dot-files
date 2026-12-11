---
name: issue-delivery
description: Deliver one agreed issue slice from its Codex issue chat through research, planning, one local implementation and independent diff review. Resume the same run after interruption, or review a committed range separately.
---

# Issue delivery

Use the issue chat as the point of contact for project sources, decisions and the final diff. A request to review runs the committed-range route below. A request to deliver an issue authorizes local implementation within its agreed scope. A planning-only request stays read-only and does not start the delivery command.

Prepare a JSON brief with `issue` and `goal` strings, a nonempty `criteria` list of acceptance-criterion strings, and optional `context` for scope, settled decisions, source evidence and the exact permissions granted for this task. Consult the project's issue, wireframe and handoff where they apply. Bring the relevant source evidence into the brief when a local phase cannot access it. Exclude prior review conclusions, implementation transcripts and historical permissions.

## Deliver an issue

For `$issue-delivery #18, <agreed slice>`, identify the owning checkout and verify that the issue chat is authorized to edit it. Check which chat owns it, its branch, staged and unstaged work, and existing project agreements. An active writer in a different chat needs coordination before starting. A delivery run reserves its checkout across interruptions and decision pauses. Participating issue chats share the reservation through the checkout’s Git metadata, even across Codex profiles. Check separately for work by other editors and tools.

Use a new private run directory outside the product repository. Keep its absolute path in the issue chat. Run [scripts/delivery.py](scripts/delivery.py) with Python 3.11+. Inform the user before invoking the independent review skills.

```sh
python3 -B scripts/delivery.py start --repo "$repo" --brief "$brief_file" --run "$run_dir"
```

The runner captures a Git snapshot of the current nonignored work, including staged files present on disk. A researcher inspects it. A planner returns steps, exact file ownership and any questions or proposed PR split. The single implementer edits an isolated copy. The runner checks the actual patch against the planned paths and applies it to the original working tree once the branch, base and starting tree still match. The user's staging area stays intact. The independent reviewer sees the original and modified trees and the issue brief. Both snapshots and the patch are kept under the run directory. The private copy contains source files, without the live checkout's ignored dependencies or environment.

For initial edits and corrections, the implementer returns `done` when the assigned edits are complete and lists pending checks in `limitations`. Independent review follows automatically. A `partial` result identifies implementation work that remains.

## Review and correct a delivery

The runner checks each blocking finding and contradicted criterion with a separate read-only reviewer on the exact trees and agreed issue contract. Only independently confirmed points with a fix inside the accepted plan go to the implementer. Preferences, disputed claims, evidence gaps and scope extensions stay with the issue chat. The implementer works in the private candidate. Each new candidate receives an independent review of the complete issue diff against the original baseline. Corrections stay private through both rounds. Before applying the reviewed result the runner checks that the live checkout still matches the pre-correction version.

When a correction appears to need extra state or a separate execution path, the implementer traces the reported case through the normal path first. Reuse or simplify that path if it meets the criteria within the approved scope. If the extra behavior is necessary, explain why in the correction summary.

Allow up to two correction rounds after the initial review. A decision or interruption resumes the same round. At the end, give the user the number of rounds and the latest reviewed tree in this issue chat. For each remaining point in the runner output, give its status, concrete consequence or evidence gap, and file and line when available. Surface questions and scope decisions here. If checkout drift or an out-of-scope edit interrupts a round, name the conflicting paths and identify the last reviewed tree when reporting its open points. Use `review.json` for the latest review. Rounds with corrections or open points also have a `review-N.json` containing the independent dispositions. Keep the raw verdict visible when the reviewers disagree. An unchanged diff can reuse its review. A terminal resume shows the saved outcome.

## Resume the existing run

For `$issue-delivery hervat de bestaande run van deze issuechat`, find the saved run path in the issue chat. If it is missing, read `issue-delivery/owner.json` under the checkout’s `git rev-parse --absolute-git-dir` and verify the recorded run, chat and issue. Run the command from this skill’s directory.

```sh
python3 -B scripts/delivery.py resume --run "$run_dir"
```

The runner checks branch, HEAD, staged entries and working-tree contents against its saved state. Completed phase results belong to their original inputs. If a surviving worker still holds the run lock, wait for it to finish and resume the same run. If that worker stopped during implementation, the runner inspects its private changes against the planned paths. An independent reviewer identifies missing criteria or blocking findings before another implementer continues from the existing files. An interrupted application of the patch resumes only for files still at their original contents. A file that matches neither recorded version needs reconciliation. Preserve the affected files and report the paths to the owning issue chat.

- **needs_decision** — inspect the questions in `state.json` and the decision ID printed by the runner. At Rikhof, consult the pilot and handoff first. Route unsettled product/UI points to Koen through the agreed project process, and scope, authorization and technical decisions to Joost. Use the question tool for choices the user needs to make. Store the actual answer in a file and run `python3 -B scripts/delivery.py resume --run "$run_dir" --decision "$decision_id" --answer-file "$answers_file"`. Retrying that submission reuses the recorded answer.
- **correction_blocked** — the writer left an incomplete private candidate and the run reached a handoff. Give the writer’s limitation, the reviewed draft and live tree IDs, and outstanding points from the final review.
- **inspect_candidate** — inspect the private candidate, reported reason and approved paths. For an incomplete writer result, ordinary resume evaluates the saved work. Changes outside the plan require the issue chat to reconcile their ownership and scope first.
- **inspect_existing** — verify the original criteria against the cited source before making a completion claim.
- **pass, incomplete or changes_required** — read `review.json`, inspect the local diff and give the reviewed tree IDs, evidence and remaining work. Resuming verifies that the current checkout still matches the reviewed result. Attribute runtime checks to their own evidence. Use the final dispositions to explain any remaining findings or verification gaps. Commit, push, PR and communications require the user's authorization.

An unfinished run retains its reservation. To hand off an idle checkout deliberately, run `python3 -B scripts/delivery.py release --run "$run_dir"` in the owning chat. The run and its files remain available. If that chat is unavailable, obtain the user’s authorization for the handoff and pass `--from-chat "$recorded_owner_id"` to `release` from the receiving chat. Resume verifies the released checkout again before claiming it. Completed runs release the reservation automatically.

For a run created before recovery support that stopped in `writing` or `applying`, verify the old writer, its children and any Git apply process have exited before using `resume --previous-worker-stopped --run "$run_dir"`. That older runner did not pass its lock to those processes. Keep application tests within the user's explicit current authorization. Apply the issue chat's MCP error and approval rules to source retrieval outside the runner.

## Review a committed range

For `$issue-delivery review #18 BASE..HEAD`, resolve the issue's repository and the two commits. For a merged change use its historical revisions. Put the brief and a new report path outside the product repository and invoke [scripts/review.py](scripts/review.py) from this skill's own directory.

```sh
python3 -B scripts/review.py --repo "$repo" --base "$base" --head "$head" \
  --brief "$brief_file" --output "$report_file"
```

The runner starts a fresh read-only Codex process against the two Git trees. It supplies the personal reviewer profile when available, checks criterion coverage and resolves source locations against the pinned blobs. Monitor the process until it returns. A nonzero exit means the review did not complete.

For a committed-range review, verify each blocking finding against the pinned source and the agreed contract and report it in the issue chat. The correction loop belongs to delivery runs.

For both routes, trace findings about unusual data states to a supported operation that can produce them and disclose what remains uncertain. Preserve the runner's verdict when giving your own assessment. Give consequential findings with locations, criterion coverage and verification gaps. Separate personal preferences from defects. Attribute runtime evidence to the exact version and check that produced it.
