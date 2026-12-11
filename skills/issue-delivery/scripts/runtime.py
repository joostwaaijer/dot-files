"""Run a single local Codex phase with a structured result and bounded tools."""

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib


def git_environment():
    return {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}


def save(path, data):
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(handle.name, path)
    directory_fd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(directory_fd)
    finally:
        os.close(directory_fd)


@dataclass(frozen=True)
class PhaseRun:
    receipts: Path
    lock_fd: int


def run_phase(role, prompt, schema, directory, *, writable=None, env=None, execution=None, name=None, accept=None):
    if execution is None:
        result = call_codex(role, prompt, schema, directory, writable, env)
        return accept(result) if accept else result
    # The cwd used to host a read-only phase can be temporary. Its input
    # (including the review tree IDs) is already bound into the prompt.
    key = hashlib.sha256(json.dumps([role, prompt, schema], sort_keys=True).encode()).hexdigest()
    receipt = execution.receipts / ((name or key) + ".json")
    if not receipt.exists():
        job = dict(role=role, prompt=prompt, schema=schema, directory=str(directory),
                   writable=str(writable) if writable else None, env=env)
        # The short-lived worker saves the result even if the issue chat or
        # its runner disappears. The inherited lock also covers the Codex CLI.
        subprocess.run([sys.executable, "-B", __file__, str(receipt), key, str(execution.lock_fd)],
                       pass_fds=(execution.lock_fd,), input=json.dumps(job).encode(), check=True)
    saved = json.loads(receipt.read_text())
    if saved["key"] != key:
        raise ValueError(f"Saved {role} result belongs to a different input: {receipt}")
    try:
        result = saved["result"]
        return accept(result) if accept else result
    except (ValueError, KeyError, TypeError, subprocess.CalledProcessError):
        # A returned answer becomes reusable only if its domain checks pass.
        # Keep rejected read-only evidence and leave the phase available to retry.
        if not writable:
            with tempfile.NamedTemporaryFile(dir=receipt.parent, prefix=receipt.stem + ".rejected-",
                                             suffix=".json", delete=False) as rejected:
                os.replace(receipt, rejected.name)
        raise


def call_codex(role, prompt, schema, directory, writable, env, pass_fds=()):
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    profile_file = home / f"agents/{role}.toml"
    profile = tomllib.loads(profile_file.read_text()) if profile_file.exists() else {}
    instructions = profile.get("developer_instructions", "")
    if role == "implementer":
        prompt += """
During a correction, before adding state or a separate execution path, trace the normal path
for the reported case. Reuse or simplify it if that resolves the finding within the approved
paths and meets the criteria. If the extra behavior is necessary, say why in your summary.

Report the status of your assigned edits. Return done when those edits are complete, even
when independent review or runtime verification is pending. Record outstanding checks in
limitations. Use partial when implementation work remains and identify the missing edits.
"""
    with tempfile.TemporaryDirectory(prefix="issue-phase-") as temp:
        schema_file = Path(temp) / "schema.json"
        result_file = Path(temp) / "result.json"
        schema_file.write_text(json.dumps(schema))
        command = [
            "codex", "--ask-for-approval", "never", "exec", "--ephemeral", "--ignore-user-config",
            "--sandbox", "workspace-write" if writable else "read-only",
            "--disable", "apps", "--disable", "plugins", "--disable", "hooks",
            "--disable", "memories", "-c", "agents.enabled=false", "-c", 'web_search="disabled"',
            "--skip-git-repo-check", "--color", "never", "--output-schema", str(schema_file),
            "--output-last-message", str(result_file),
        ]
        if writable:
            command.extend(["--add-dir", str(writable)])
        if profile.get("model"):
            command.extend(["--model", profile["model"]])
        if profile.get("model_reasoning_effort"):
            command.extend(["-c", "model_reasoning_effort=" + json.dumps(profile["model_reasoning_effort"])])
        with tempfile.TemporaryFile() as log:
            result = subprocess.run(command + ["-"], cwd=directory, env={**git_environment(), **(env or {})},
                                    input=(prompt + "\nRole guidance within these limits:\n" + instructions).encode(),
                                    stdout=log, stderr=subprocess.STDOUT, pass_fds=pass_fds)
            if result.returncode:
                log.seek(0)
                errors = [line[:400] for line in log.read().decode(errors="replace").splitlines()
                          if line.lower().startswith(("error", "fatal"))]
                raise ValueError(f"{role} exited {result.returncode}. " + " ".join(errors[-3:]))
        return json.loads(result_file.read_text())

if __name__ == "__main__":
    try:
        receipt, key, lock_fd = sys.argv[1:]
        result = call_codex(**json.load(sys.stdin), pass_fds=(int(lock_fd),))
        save(Path(receipt), {"key": key, "result": result})
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"Phase interrupted: {error}")
