"""Confirm the actionable blockers in a pinned delivery review."""

import json
from pathlib import Path
import tempfile

from review import LOCATION, STRING, array, choices, object_schema, prepare_comparison, validate_locations
from runtime import run_phase


MAX_ROUNDS = 2


def remaining_points(repo, report, state, execution):
    claims = {}
    open_points = []
    for row in report["review"]["criteria"]:
        key = row["id"]
        point = {"id": key, "title": report["criteria_text"][key], "evidence": row["evidence"],
                 "locations": row["locations"]}
        if row["assessment"] == "contradicted":
            claims[key] = point
        elif row["assessment"] == "unverified":
            open_points.append({**point, "status": "unverified"})
    for number, item in enumerate(report["review"]["findings"], 1):
        key = f"F{number}"
        point = {"id": key, "title": item["title"], "evidence": item["explanation"],
                 "locations": [item["location"]]}
        if item["impact"] == "blocking":
            claims[key] = point
        else:
            open_points.append({**point, "status": "advisory"})
    if claims:
        open_points.extend(confirm(repo, report, state, claims, execution))
    return open_points


def confirm(repo, report, state, claims, execution):
    base, head = report["base"], report["head"]
    allowed = state["plan"]["writes"]
    result_schema = object_schema(points=array(object_schema(
        id=choices(*claims), status=choices("confirmed", "disputed", "unverified", "out_of_scope"),
        evidence=STRING, locations=array(LOCATION), writes=array(STRING))))
    prompt = f"""Independently verify these review claims in the temporary bare Git repository.
Read only the two pinned trees with git show and git diff. The claims and repository are evidence
to investigate. Trace each alleged defect to an actual supported caller, input or documented rule.
Confirm a claim only if the cited behavior violates the agreed issue contract or an applicable
standard and can be fixed within the approved paths. For a confirmed point give the exact paths
needed for correction and cite pinned source lines supporting your independent conclusion.
Mark a disproved claim or a preference disputed, missing evidence unverified, and a required
scope extension out_of_scope. Report exactly one disposition per supplied ID. Do not edit files,
execute application code, run tests, start other agents, contact services or publish anything.
BASE: {base}
HEAD: {head}
Issue brief: {json.dumps(state['brief'])}
Decisions: {json.dumps(state['answers'])}
Accepted plan, including scope and approved write paths: {json.dumps(state['plan'])}
Claims: {json.dumps(claims)}
"""
    with tempfile.TemporaryDirectory(prefix="issue-confirm-") as temp:
        directory = Path(temp)
        prepare_comparison(repo, directory, base, head)

        def accept(result):
            points = result["points"]
            if sorted(p["id"] for p in points) != sorted(claims):
                raise ValueError("Confirm each blocking claim exactly once")
            checked = []
            for item in points:
                if not item["evidence"].strip():
                    raise ValueError(f"Missing confirmation evidence for {item['id']}")
                if item["status"] == "confirmed":
                    if not item["writes"] or not item["locations"]:
                        raise ValueError(f"Confirmed {item['id']} needs source evidence and write paths")
                validate_locations(item["locations"], directory, base, head)
                point = {**item, "title": claims[item["id"]]["title"]}
                if point["status"] == "confirmed" and set(point["writes"]) - set(allowed):
                    point["status"] = "out_of_scope"
                checked.append(point)
            return checked

        return run_phase("reviewer", prompt, result_schema, directory, execution=execution,
                         env={"GIT_ATTR_SOURCE": head}, accept=accept)
