"""Write the tables the dataset viewer shows (split `models` of each subset).

- `models_main.jsonl` (subset `main`): only the `main` versions
- `models_versioned.jsonl` (subset `versioned`): only the tagged versions

Each row is a flat summary of an indexed version (from `index.json`), joined with its latest
`gradio-space` test result (`models/<user>/<repo>/<version>/tests/gradio-space.json`,
written by `remote_test.py`). Test columns are empty for versions without such a result.

A result is `stale` once the tested `bioimageio.yaml` differs from the `sha256` in
`index.json`. `remote_test.py` rewrites the tables after each run; rerun this script
(standard library only) after every change to `index.json`:

    python scripts/models_table.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
ID_PREFIX = "huggingface/bioimage-io/curated/models/"
FILE_URL = "https://huggingface.co/datasets/bioimage-io/curated/resolve/main/"
BACKEND = "gradio-space"
OUT_MAIN = REPO / "models_main.jsonl"
OUT_VERSIONED = REPO / "models_versioned.jsonl"


def result_columns(result: dict[str, Any]) -> dict[str, Any]:
    """Flat summary of a test result (without `stale` and `result`)."""
    test_model = result.get("test_model", {})
    predict = result.get("predict", {})
    server_env = test_model.get("server_env", {})
    return {
        "tested_at": result.get("tested_at"),
        "test_model": test_model.get("status"),
        "predict": predict.get("status"),
        "format_version": test_model.get("summary", {}).get("format_version"),
        "server_commit": result.get("server_commit"),
        "server_core": server_env.get("bioimageio.core"),
        "server_spec": server_env.get("bioimageio.spec"),
        "error": result.get("error")
        or test_model.get("error")
        or predict.get("error")
        or None,
    }


def test_columns(result_path: Path, indexed_sha256: str) -> dict[str, Any]:
    if not result_path.exists():
        return dict.fromkeys(
            (
                "tested_at",
                "test_model",
                "predict",
                "stale",
                "format_version",
                "server_commit",
                "server_core",
                "server_spec",
                "error",
                "result",
            )
        )

    result = json.loads(result_path.read_text())
    columns = result_columns(result)
    return {
        "tested_at": columns.pop("tested_at"),
        "test_model": columns.pop("test_model"),
        "predict": columns.pop("predict"),
        "stale": result.get("description_sha256") != indexed_sha256,
        **columns,
        "result": FILE_URL + result_path.relative_to(REPO).as_posix(),
    }


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    _ = path.write_text("".join(json.dumps(r) + "\n" for r in rows))


def write_tables() -> list[Path]:
    index = json.loads((REPO / "index.json").read_text())
    rows: list[dict[str, Any]] = []
    for item in index["items"]:
        model_id = item["id"].removeprefix(ID_PREFIX)
        for v in item["versions"]:
            folder = REPO / "models" / model_id / v["version"]
            rows.append(
                {
                    "id": model_id,
                    "version": v["version"],
                    "created_at": v["created_at"],
                    "updated": v["updated"],
                    **test_columns(folder / "tests" / f"{BACKEND}.json", v["sha256"]),
                }
            )

    write_jsonl(OUT_MAIN, [r for r in rows if r["version"] == "main"])
    write_jsonl(OUT_VERSIONED, [r for r in rows if r["version"] != "main"])
    return [OUT_MAIN, OUT_VERSIONED]


if __name__ == "__main__":
    for path in write_tables():
        print(f"wrote {path.relative_to(REPO)}")
