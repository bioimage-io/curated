"""Write `test_summary.jsonl`: one flat row per test result file.

Collects all `models/<user>/<repo>/<version>/tests/<backend>.json` written by
`remote_test.py` (which calls this at the end of each run). The dataset viewer shows the
summary as the `tests` subset; the full results stay in the result files.

A result is `stale` once the tested `bioimageio.yaml` differs from the `sha256` in
`index.json`, or the version is no longer indexed. Rerun this script after changing
`index.json`:

    python scripts/test_summary.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
ID_PREFIX = "huggingface/bioimage-io/curated/models/"
FILE_URL = "https://huggingface.co/datasets/bioimage-io/curated/resolve/main/"
OUT = REPO / "test_summary.jsonl"


def summarize(path: Path, indexed_sha256: dict[tuple[str, str], str]) -> dict[str, Any]:
    rel = path.relative_to(REPO)
    # models/<user>/<repo>/<version>/tests/<backend>.json
    _, user, repo, version, _, _ = rel.parts
    model_id = f"{ID_PREFIX}{user}/{repo}"
    result = json.loads(path.read_text())
    test_model = result.get("test_model", {})
    predict = result.get("predict", {})
    server_env = test_model.get("server_env", {})
    error = (
        result.get("error") or test_model.get("error") or predict.get("error") or None
    )
    return {
        "id": model_id,
        "version": version,
        "backend": result.get("backend"),
        "tested_at": result.get("tested_at"),
        "test_model": test_model.get("status"),
        "predict": predict.get("status"),
        "stale": indexed_sha256.get((model_id, version))
        != result.get("description_sha256"),
        "format_version": test_model.get("summary", {}).get("format_version"),
        "server_core": server_env.get("bioimageio.core"),
        "server_spec": server_env.get("bioimageio.spec"),
        "error": error,
        "server": result.get("server"),
        "description_sha256": result.get("description_sha256"),
        "result": FILE_URL + rel.as_posix(),
    }


def write_summary() -> Path:
    index = json.loads((REPO / "index.json").read_text())
    indexed_sha256 = {
        (item["id"], v["version"]): v["sha256"]
        for item in index["items"]
        for v in item["versions"]
    }
    rows = [
        summarize(p, indexed_sha256)
        for p in sorted(REPO.glob("models/*/*/*/tests/*.json"))
    ]
    OUT.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return OUT


if __name__ == "__main__":
    print(f"wrote {write_summary().relative_to(REPO)}")
