# Work log

Compact, chronological record of changes to this repository. Details per model, including
how each version was added and every `main` update, are in the model's own work log
(`models/<user>/<repo>/WORKLOG.md`). Open items are tracked in
[README.md](README.md#open-items).

## 2026-11-30

- **[`thefynnbe/ambitious-sloth`](models/thefynnbe/ambitious-sloth/WORKLOG.md):** added
  `main` and `1.3`.
- **`yzx9/stardist-2d-versatile-fluo-onnx`:** added. The same day it was removed again,
  superseded by the re-export below because of its fixed 512×512 input.
- **[`thefynnbe/stardist-2d-versatile-fluo`](models/thefynnbe/stardist-2d-versatile-fluo/WORKLOG.md)
  (AI-generated package):** ONNX re-export with dynamic input size. Published `1.0`, `1.1`
  and `2.0`; `2.0` adds `stardist_postprocessing` and uses model format 0.5.12. Indexed:
  `main`, `2.0`, `1.1`.
- **Released `bioimageio.spec` 0.5.12.0:** fails every validation with pydantic 2.14
  (`'index_key' is expected to be an integer or a string`). It works with pydantic 2.13.5.
- **`bioimageio.spec` fix** (local `spec-bioimage-io`, `dev` branch, uncommitted):
  `load_description("huggingface/<user>/<repo>/<version>")` now resolves the version
  as-is instead of `v<version>` (`resolve_huggingface_source`, tests, changelog 0.5.15.1).
- **Pinned `main` copies:** the `main` descriptions now reference files by the full commit
  hash that `main` pointed to, not by `resolve/main`. External pushes can no longer break
  them. Updated `index.json` (sha256; `created_at` is the date of the pinned commit). Each
  update is recorded in the model's work log.
- **Remote tests** against `bioimage-io/bioimage-io-gradio-server` from conda env `dev2`:
  - `/test_model` (server-side `bioimageio test`) passes for `ambitious-sloth` `1.3` and
    `stardist-2d-versatile-fluo` `2.0`.
  - Remote `predict` fails with a sample-serialization error, because the client (core
    0.12.0 dev) and the server (core 0.11.0) use different wire formats.
