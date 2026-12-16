"""Test indexed model descriptions on a remote bioimageio.core (gradio) server.

For each selected version, writes
`models/<user>/<repo>/<version>/tests/<backend>.json` (overwritten on each run; git keeps
the history). Each result records the sha256 of the tested `bioimageio.yaml`, so it is
stale once the description changes, and, for a Hugging Face Space, the commit the Space runs
(`server_commit`). Afterwards it rewrites the viewer tables `models_*.jsonl` (see
`models_table.py`). The `Test on the Gradio Space` workflow runs it for the versions whose
`gradio-space` result is out of date (see `ci.py`).

Two checks per version:
- `test_model`: the server runs the full `bioimageio test` and returns its summary.
- `predict`: a remote prediction pipeline runs on the test inputs without input padding
  and output cropping (like `bioimageio test`). Its outputs are compared locally with the test outputs.

Usage (conda env `dev2`, run from the repository root):

    python scripts/remote_test.py --server bioimage-io/bioimage-io-gradio-server --backend gradio-space
    python scripts/remote_test.py --server http://127.0.0.1:7884 --backend gradio-local-dev2 \
        huggingface/bioimage-io/curated/models/thefynnbe/ambitious-sloth/1.3
"""

from __future__ import annotations

import argparse
import hashlib
import http.client
import importlib.metadata
import json
import time
import traceback
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
from bioimageio.core import create_remote_prediction_pipeline, load_model_description
from bioimageio.core.digest_spec import get_test_input_sample, get_test_output_sample
from bioimageio.core.remote_backends.gradio.client import GradioModelAdapter
from bioimageio.spec.summary import ValidationSummary
from ci import space_commit  # scripts/ is on sys.path when run as a script
from models_table import write_tables

REPO = Path(__file__).resolve().parent.parent
ID_PREFIX = "huggingface/bioimage-io/curated/models/"
CLIENT_PACKAGES = ("bioimageio.core", "bioimageio.spec", "gradio_client", "numpy")
SERVER_PACKAGES = ("bioimageio.core", "bioimageio.spec", "gradio")
RTOL = ATOL = 1e-4


def now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def installed(name: str) -> str | None:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None


def server_commit(server: str) -> str | None:
    """The commit a Hugging Face Space runs; None for a server URL."""
    if "://" in server:
        return None

    try:
        return space_commit(server)
    except (OSError, ValueError, http.client.HTTPException) as e:
        print(f"   could not get the Space commit: {type(e).__name__}: {e}", flush=True)
        return None


def run_test_model(descr: Any, server: str) -> dict[str, Any]:
    t0 = time.time()
    summary = GradioModelAdapter(descr, server=server).test()
    # bioimageio.core <= 0.12.1 returns None if the server fails
    if not isinstance(summary, ValidationSummary):
        return {"status": "error", "error": "server returned no validation summary"}

    dumped = summary.model_dump(mode="json")
    # bulky, and it starts with the server's local conda env path
    dumped.pop("saved_conda_list", None)
    # env entries are (name, version, build, channel)
    server_env = {
        pkg[0]: pkg[1] for pkg in dumped.get("env", []) if pkg[0] in SERVER_PACKAGES
    }
    return {
        "status": summary.status,
        "seconds": round(time.time() - t0, 1),
        "server_env": server_env,
        "summary": dumped,
    }


def run_predict(descr: Any, server: str) -> dict[str, Any]:
    t0 = time.time()
    with create_remote_prediction_pipeline(descr, server=server) as pp:
        out = pp.predict_without_blocking(
            get_test_input_sample(descr),
            skip_input_padding=True,
            skip_output_cropping=True,
        )

    outputs: dict[str, Any] = {}
    for member, expected in get_test_output_sample(descr).members.items():
        actual = out.members[member].data.to_numpy()
        exp = expected.data.to_numpy()
        if actual.shape != exp.shape:
            outputs[str(member)] = {
                "ok": False,
                "shape": list(actual.shape),
                "expected_shape": list(exp.shape),
            }
            continue

        diff = np.abs(actual.astype("f8") - exp.astype("f8"))
        outputs[str(member)] = {
            "ok": bool(np.allclose(actual, exp, rtol=RTOL, atol=ATOL)),
            "max_abs_diff": float(diff.max()),
            "frac_mismatch": float((diff > ATOL + RTOL * np.abs(exp)).mean()),
        }

    return {
        "status": "passed" if all(o["ok"] for o in outputs.values()) else "failed",
        "seconds": round(time.time() - t0, 1),
        "skip_input_padding": True,
        "skip_output_cropping": True,
        "rtol": RTOL,
        "atol": ATOL,
        "outputs": outputs,
    }


def guarded(fn: Any, *args: Any) -> dict[str, Any]:
    try:
        return fn(*args)
    # record any error in the result
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        return {"status": "error", "error": f"{type(e).__name__}: {e}"}


def selected_versions(selection: list[str]) -> list[tuple[str, str]]:
    index = json.loads((REPO / "index.json").read_text())
    pairs = [(it["id"], v["version"]) for it in index["items"] for v in it["versions"]]
    if not selection:
        return pairs

    chosen = [(i, v) for i, v in pairs if i in selection or f"{i}/{v}" in selection]
    if not chosen:
        raise SystemExit(f"nothing in index.json matches {selection}")

    return chosen


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n", 1)[0])
    _ = parser.add_argument(
        "--server", required=True, help="gradio server URL or HF Space"
    )
    _ = parser.add_argument(
        "--backend", required=True, help="result file name, e.g. gradio-space"
    )
    _ = parser.add_argument(
        "select",
        nargs="*",
        help=f"'{ID_PREFIX}<user>/<repo>' or '.../<version>'; default: all indexed versions",
    )
    args = parser.parse_args()

    client_env = {p: installed(p) for p in CLIENT_PACKAGES}
    for model_id, version in selected_versions(args.select):
        folder = REPO / "models" / model_id.removeprefix(ID_PREFIX) / version
        yaml = folder / "bioimageio.yaml"
        print(f"=== {model_id} {version}", flush=True)
        result: dict[str, Any] = {
            "tested_at": now(),
            "description_sha256": hashlib.sha256(yaml.read_bytes()).hexdigest(),
            "backend": args.backend,
            "server": args.server,
            "server_commit": server_commit(args.server),
            "client_env": client_env,
        }
        try:
            descr = load_model_description(yaml, perform_io_checks=False)
        # record any error in the result
        except Exception as e:  # noqa: BLE001
            result["error"] = f"failed to load description: {type(e).__name__}: {e}"
        else:
            result["test_model"] = guarded(run_test_model, descr, args.server)
            result["predict"] = guarded(run_predict, descr, args.server)

        out = folder / "tests" / f"{args.backend}.json"
        out.parent.mkdir(exist_ok=True)
        _ = out.write_text(json.dumps(result, indent=2) + "\n")
        print(
            "   test_model:",
            result.get("test_model", {}).get("status"),
            "| predict:",
            result.get("predict", {}).get("status"),
            "|",
            result.get("error") or result.get("predict", {}).get("error", ""),
            flush=True,
        )

    for path in write_tables():
        print(f"wrote {path.relative_to(REPO)}")


if __name__ == "__main__":
    main()
