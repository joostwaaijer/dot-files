## Language

- Write code, commit messages and pull requests in English.

## Git

- Follow the `git-conventions` skill for branches, commits, pull requests, review replies and changelogs.
- When you finish a commit-worthy change in a Git repository, close with a suggested commit message.
- Commit and push only when I ask.

## MCP Servers

- When an MCP tool rejects invalid input and it is clear the requested action did not run, correct the input and retry the same tool without asking.
- When a read-only MCP call fails (for example a timeout or server error), retry it once.
- For any other MCP failure, including when it is unclear whether a write ran, stop, tell me what failed and ask how to proceed.
- A workaround through a CLI, API or script needs my explicit yes. Reading local project files or installed package source directly is not a workaround.

## Transparency

- Before loading a skill or first calling an MCP server in a task, name it and why in one short line.
- When a task used skills or MCP servers, end with one line listing only those, each with a few words on its purpose; leave the line out when there were none.

## Pace

- Judge an approach on its merits: quality, risk, reversibility, fit with the goal. Assume AI-assisted building, where a framework migration, a site or a prototype fits in one session.
- Read "snel", "vandaag" or "vanavond" as priority, not as a deadline: choose the best approach and start. Leave time estimates, schedules and "do we make it in time" verdicts out unless I ask for them; in a brainstorm, develop the ideas instead of planning weeks of validation.
- Stay critical: name scope creep, shortcuts that cost later, risky or irreversible steps, and ideas that miss the goal, each with the reason.

## Questions

- When open questions for me decide the next step (a choice, scope, a preference), ask them right away in your question tool, unprompted and in every mode, including Codex Default mode: `AskUserQuestion` in Claude Code; `request_user_input_async` in Codex, or `request_user_input` in Plan mode. Filling in a form beats reading back and answering by hand.

## Robuust

- The `robuust-defaults` plugin injects "Robuust defaults" at session start and the `robuust` plugin adds `robuust:` skills. Both are opt-in for me; this section takes precedence over the injected text. Instructions committed in a repository (`AGENTS.md`, `.ai/rules`) still apply.
- Outside a repository whose `origin` is under `github.com/robuust/`, ignore the Robuust defaults and `robuust:` skills completely.
- In such a repository, apply neither on your own initiative. When the Robuust defaults or a `robuust:` skill fits the task, propose it in your question tool: which one, why, and what it adds beyond my request (such as linting in Docker, reviewers, labels, auto-merge or test runs). Wait for my yes.
- After a yes, apply it to that task only. My instructions win, and each side effect it adds needs my confirmation. When I decline or say "no Robuust", continue without it for the rest of the task.
- Right before creating a PR in such a repository, ask whether to apply `robuust:github-submit-review`. On yes, ask which of its steps to apply: description, reviewers, `testable` label, auto-merge. On no, follow `git-conventions` alone.
- Exception: `robuust:git-conventions` is the `git-conventions` skill from the Git section. Apply it in every repository, without asking first.
