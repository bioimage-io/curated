"""Helpers for the GitHub workflows in `.github/workflows/` (standard library only).

    python3 scripts/ci.py select [--force] [--max-age-days N] [SELECT ...]
    python3 scripts/ci.py requirements --commit <Space commit>
    python3 scripts/ci.py report [--message-file <path>]

`select` prints the indexed versions whose `gradio-space` result is out of date: missing,
stale (the description changed), from another commit of the Space, or older than
`--max-age-days` (default 7; a restarted Space may run updated dependencies without a new
commit). With `--force`, it selects up-to-date versions too. It selects nothing while the Space
builds or starts (a later run tests it), fails if the Space is broken, and wakes the Space if
it sleeps and there is something to test.

`requirements` prints the pip requirements of a client that matches the Space at a commit: its
`bioimageio.core` (with the `gradio-client` extra) and `bioimageio.spec` requirements, and the
`gradio_client` version that its Gradio `sdk_version` pins.

`report` compares the `gradio-space` results in the working tree with `HEAD`. It writes a summary
of the tested versions (also to the GitHub job summary), adds a row to the "Tests" table in the
model's `WORKLOG.md` for each version whose status changed, writes a commit message, and counts
regressions (versions that passed before and don't pass now).

Under GitHub Actions, the commands also set step outputs: `select`: `commit`, `versions`;
`requirements`: `python`; `report`: `regressions`.
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from models_table import BACKEND, ID_PREFIX, REPO, result_columns

SPACE = "bioimage-io/bioimage-io-gradio-server"
# Space stages: https://huggingface.co/docs/huggingface_hub/package_reference/space_runtime
BROKEN = ("NO_APP_FILE", "CONFIG_ERROR", "BUILD_ERROR", "RUNTIME_ERROR")
WAKE_TIMEOUT_MIN = 15
TESTS_TABLE_HEAD = [
    "| Date (UTC) | Version | Setup | Result |",
    "| --- | --- | --- | --- |",
]


def fetch(url: str) -> bytes:
    request = urllib.request.Request(
        url, headers={"User-Agent": "bioimage-io-curated-ci"}
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def space_runtime(space: str = SPACE) -> dict[str, Any]:
    """Runtime of a Hugging Face Space, e.g. its `stage` and the commit it runs (`sha`)."""
    return json.loads(fetch(f"https://huggingface.co/api/spaces/{space}/runtime"))


def space_commit(
    space: str = SPACE, runtime: dict[str, Any] | None = None
) -> str | None:
    """The commit a Hugging Face Space runs.

    The runtime of a sleeping Space has no `sha`. Then this is the latest commit of the Space
    repo, which the Space has built (a push rebuilds it) and runs when it wakes up.
    """
    runtime = space_runtime(space) if runtime is None else runtime
    if sha := runtime.get("sha"):
        return sha

    return json.loads(fetch(f"https://huggingface.co/api/spaces/{space}")).get("sha")


def set_outputs(**outputs: str) -> None:
    if path := os.environ.get("GITHUB_OUTPUT"):
        with open(path, "a") as f:
            f.writelines(f"{k}={v}\n" for k, v in outputs.items())


def short(commit: str | None) -> str:
    return commit[:8] if commit else "none"


def cell(text: Any) -> str:
    return str(text).replace("\n", " ").replace("|", "\\|")


# --- select ---------------------------------------------------------------------------


def result_path(model_id: str, version: str) -> Path:
    model = model_id.removeprefix(ID_PREFIX)
    return REPO / "models" / model / version / "tests" / f"{BACKEND}.json"


def outdated(
    commit: str, max_age: timedelta, force: bool, selection: list[str]
) -> dict[str, str]:
    """Map `<id>/<version>` of the versions to test to the reason."""
    index = json.loads((REPO / "index.json").read_text())
    now = datetime.now(UTC)
    reasons: dict[str, str] = {}
    matched = False
    for item in index["items"]:
        for v in item["versions"]:
            key = f"{item['id']}/{v['version']}"
            if selection and item["id"] not in selection and key not in selection:
                continue

            matched = True
            path = result_path(item["id"], v["version"])
            if not path.exists():
                reasons[key] = "no result"
                continue

            result = json.loads(path.read_text())
            tested_at = datetime.fromisoformat(result["tested_at"])
            if result.get("description_sha256") != v["sha256"]:
                reasons[key] = "description changed"
            elif result.get("server_commit") != commit:
                reasons[key] = (
                    f"tested on Space commit {short(result.get('server_commit'))}"
                )
            elif now - tested_at > max_age:
                reasons[key] = f"tested {tested_at:%Y-%m-%d}"
            elif force:
                reasons[key] = "forced"

    if selection and not matched:
        sys.exit(f"nothing in index.json matches {selection}")

    return reasons


def wake(runtime: dict[str, Any]) -> None:
    domain = runtime["domains"][0]["domain"]
    print(f"waking up the Space ({domain})", flush=True)
    try:
        _ = fetch(f"https://{domain}/")
    # the first request may time out or fail while the Space starts
    except (OSError, http.client.HTTPException) as e:
        print(f"  {type(e).__name__}: {e}", flush=True)

    deadline = time.monotonic() + WAKE_TIMEOUT_MIN * 60
    while (stage := space_runtime()["stage"]) != "RUNNING":
        if stage in BROKEN:
            sys.exit(f"::error::Space {SPACE} is broken: {stage}")
        if time.monotonic() > deadline:
            sys.exit(
                f"::error::Space {SPACE} is still {stage} after {WAKE_TIMEOUT_MIN} min"
            )
        time.sleep(15)


def cmd_select(args: argparse.Namespace) -> None:
    runtime = space_runtime()
    stage = runtime["stage"]
    commit = space_commit(runtime=runtime)
    print(f"Space {SPACE}: {stage}, commit {commit}")
    if stage in BROKEN:
        sys.exit(f"::error::Space {SPACE} is broken: {stage} (commit {commit})")

    if not commit:
        sys.exit(f"::error::could not get the commit of Space {SPACE} ({stage})")

    if stage not in ("RUNNING", "SLEEPING"):
        print(
            f"::notice::Space {SPACE} is {stage}; nothing tested, a later run will test it"
        )
        set_outputs(commit=commit, versions="")
        return

    reasons = outdated(
        commit, timedelta(days=args.max_age_days), args.force, args.select
    )
    for key, reason in reasons.items():
        print(f"  {key}: {reason}")
    if not reasons:
        print("all selected results are up to date")
    elif stage == "SLEEPING":
        wake(runtime)
        # the commit of a sleeping Space was taken from its repo; check the running one
        if (running := space_commit()) and running != commit:
            print(f"the Space runs commit {running}, not {commit}")
            commit = running
            reasons = outdated(
                commit, timedelta(days=args.max_age_days), args.force, args.select
            )

    set_outputs(commit=commit, versions=" ".join(reasons))


# --- requirements ---------------------------------------------------------------------


def cmd_requirements(args: argparse.Namespace) -> None:
    raw = f"https://huggingface.co/spaces/{SPACE}/raw/{args.commit}/"
    requirements: list[str] = []
    for line in fetch(raw + "requirements.txt").decode().splitlines():
        line = re.split(r"\s+#", line)[0].strip()
        if m := re.fullmatch(
            r"(bioimageio[._-](core|spec))(\[[^\]]*\])?(.*)", line, re.IGNORECASE
        ):
            extra = "[gradio-client]" if m[2].lower() == "core" else ""
            requirements.append(f"{m[1]}{extra}{m[4]}")

    if not any(
        re.match(r"bioimageio[._-]core", r, re.IGNORECASE) for r in requirements
    ):
        requirements.insert(0, "bioimageio.core[gradio-client]")

    card = fetch(raw + "README.md").decode()
    sdk = re.search(r"^sdk_version:\s*['\"]?([\w.]+)", card, re.MULTILINE)
    python = re.search(r"^python_version:\s*['\"]?([\w.]+)", card, re.MULTILINE)
    gradio_client = "gradio_client"
    if sdk:
        info = json.loads(fetch(f"https://pypi.org/pypi/gradio/{sdk[1]}/json"))["info"]
        pins = [
            r.split(";")[0].strip()
            for r in info["requires_dist"]
            if re.match(r"gradio[-_]client\s*==", r)
        ]
        gradio_client = pins[0] if pins else gradio_client
    requirements.append(gradio_client)

    print("\n".join(requirements))
    # the default Python version of Spaces
    set_outputs(python=python[1] if python else "3.10")


# --- report ---------------------------------------------------------------------------


def changed_results() -> list[str]:
    status = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=all", "--", "models"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return sorted(
        p
        for p in (line[3:] for line in status.splitlines())
        if p.endswith(f"/tests/{BACKEND}.json")
    )


def at_head(path: str) -> dict[str, Any] | None:
    proc = subprocess.run(
        ["git", "show", f"HEAD:{path}"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )
    return json.loads(proc.stdout) if proc.returncode == 0 else None


def status(result: dict[str, Any] | None) -> str:
    if result is None:
        return "no result"

    c = result_columns(result)
    if c["test_model"] is None and c["predict"] is None:
        return "error"

    return f"test_model {c['test_model']}, predict {c['predict']}"


def passed(result: dict[str, Any] | None) -> bool:
    return result is not None and status(result) == "test_model passed, predict passed"


def outcome(result: dict[str, Any]) -> str:
    """Status plus the first error, for results that don't pass."""
    error = result_columns(result)["error"]
    if passed(result) or not error:
        return status(result)

    error = error if len(error) <= 200 else error[:200] + "…"
    return f"{status(result)}: {error}"


def setup(result: dict[str, Any], run_url: str | None) -> str:
    c = result_columns(result)
    text = f"`{BACKEND}`" + (f" CI ([run]({run_url}))" if run_url else "")
    text += f", Space commit `{short(c['server_commit'])}`"
    if c["server_core"]:
        text += f", core {c['server_core']} / spec {c['server_spec']}"
    return text


def add_worklog_row(path: Path, row: str) -> None:
    """Append `row` to the first table in the "## Tests" section (created if missing)."""
    lines = path.read_text().splitlines() if path.exists() else []
    if "## Tests" not in lines:
        lines += ["", "## Tests"] if lines else ["## Tests"]

    start = lines.index("## Tests")
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
        len(lines),
    )
    table = [i for i in range(start + 1, end) if lines[i].startswith("|")]
    if table:
        i = table[0]
        while i < end and lines[i].startswith("|"):
            i += 1
        lines.insert(i, row)
    else:
        lines[start + 1 : start + 1] = ["", *TESTS_TABLE_HEAD, row]

    _ = path.write_text("\n".join(lines) + "\n")


def cmd_report(args: argparse.Namespace) -> None:
    run_url = None
    if os.environ.get("GITHUB_RUN_ID"):
        run_url = "{GITHUB_SERVER_URL}/{GITHUB_REPOSITORY}/actions/runs/{GITHUB_RUN_ID}".format(
            **os.environ
        )

    table = ["| Model | Version | Result | Before |", "| --- | --- | --- | --- |"]
    commits: set[str] = set()
    n_passed = 0
    regressions: list[str] = []
    changes: dict[tuple[str, str, str, str], list[str]] = defaultdict(list)
    for path in changed_results():
        _, user, repo, version, *_ = path.split("/")
        model = f"{user}/{repo}"
        new = json.loads((REPO / path).read_text())
        old = at_head(path)
        commits.add(short(new.get("server_commit")))
        n_passed += passed(new)
        mark = "✅" if passed(new) else "❌"
        if passed(old) and not passed(new):
            regressions.append(f"{model} {version}")
            mark = "🔻"

        table.append(
            f"| `{model}` | `{version}` | {mark} {cell(outcome(new))} | {cell(status(old))} |"
        )
        if status(new) != status(old):
            changes[(model, setup(new, run_url), outcome(new), status(old))].append(
                version
            )

    today = datetime.now(UTC).strftime("%Y-%m-%d")
    for (model, test_setup, result, before), versions in changes.items():
        row = f"| {today} | {', '.join(f'`{v}`' for v in versions)} | {test_setup} | {cell(result)}"
        row += f" (before: {cell(before)}) |" if before != "no result" else " |"
        add_worklog_row(REPO / "models" / model / "WORKLOG.md", row)

    n = len(table) - 2
    title = (
        f"Test {n} version{'s' * (n != 1)} on {BACKEND} "
        f"(Space commit {', '.join(sorted(commits))}): {n_passed} passed"
    )
    report = "\n".join(
        [
            f"### {title}",
            "",
            *(table if n else ["No result changed."]),
            "",
            f"Status changes (added to the work logs): {sum(map(len, changes.values()))}",
            f"Regressions: {', '.join(regressions) or 'none'}",
        ]
    )
    print(report)
    if path := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(path, "a") as f:
            _ = f.write(report + "\n")

    if args.message_file:
        body = [
            f"{model} {', '.join(versions)}: {result} (before: {before})"
            for (model, _, result, before), versions in changes.items()
        ]
        if run_url:
            body.append(run_url)
        args.message_file.write_text(
            "\n\n".join([title, "\n".join(body)]).strip() + "\n"
        )

    set_outputs(regressions=str(len(regressions)))


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n", 1)[0])
    sub = parser.add_subparsers(required=True)

    select = sub.add_parser("select", help="versions whose results are out of date")
    _ = select.add_argument(
        "--force", action="store_true", help="also up-to-date versions"
    )
    _ = select.add_argument("--max-age-days", type=float, default=7)
    _ = select.add_argument(
        "select",
        nargs="*",
        help=f"'{ID_PREFIX}<user>/<repo>' or '.../<version>'; default: all indexed versions",
    )
    select.set_defaults(func=cmd_select)

    requirements = sub.add_parser("requirements", help="client matching the Space")
    _ = requirements.add_argument("--commit", required=True, help="Space commit")
    requirements.set_defaults(func=cmd_requirements)

    report = sub.add_parser("report", help="summarize changed results")
    _ = report.add_argument(
        "--message-file", type=Path, help="write a commit message here"
    )
    report.set_defaults(func=cmd_report)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
