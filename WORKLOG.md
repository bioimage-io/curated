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
- **Pinned tag copies** (`1.3`, `1.1`, `2.0`) to the commits their tags point to, like
  `main`. All five copies validate with IO checks. `index.json` gets an `updated`
  timestamp per version (last change of the yaml in this repo).
- **Test results layout:** `models/<user>/<repo>/<version>/tests/<backend>.json`, written by
  [`scripts/remote_test.py`](scripts/remote_test.py) (see README, "Test results"). All five
  versions pass `test_model` and remote `predict` on the redeployed Space (`fde9c633`,
  core 0.12.0) and on a local dev2 server.
- **Remote tests** against `bioimage-io/bioimage-io-gradio-server` from conda env `dev2`:
  - `/test_model` (server-side `bioimageio test`) passes for `ambitious-sloth` `1.3` and
    `stardist-2d-versatile-fluo` `2.0`.
  - Remote `predict` fails with a sample-serialization error, because the client (core
    0.12.0 dev) and the server (core 0.11.0) use different wire formats.
- **Local server tests** (dev2: core 0.12.0, spec `dev` `cdd0f4ac`, server on
  `127.0.0.1:7884`): all 5 indexed versions pass `/test_model` and remote `predict` on their
  test inputs. Details are in the per-model work logs. Finding: the default halo padding
  changes `scale_range` statistics (see open items).
- **`bioimage-io-gradio-server`** (local repo, uncommitted): `requirements.txt` now pins
  core 0.12.0 (`origin/main` `a7f42b6e`) and spec `dev` (`cdd0f4ac`) by commit; Space
  `sdk_version` 6.17.3 → 6.30.0 (gradio in dev2); README usage examples fixed. Not deployed.
- **Candidate search on the Hub** (keyword and tag search, checked against the
  bioimage.io collection for duplicates). Nothing added yet. Shortlist:
  `fedeceri/cochlea-hair-cell-binary-segmentation-unet2d`,
  `KapoorLabs-Copenhagen/xenopus-stardist3d-nuclei-mari`,
  `Podtyazhki1337/3d-neurons-segmentation` (StarDist3D subset), `keejkrej/spotiflow-onnx`,
  `rajlab/condensatepose-model`. Excluded as duplicates of bioimage.io models:
  `mouseland/cellpose-sam` and its re-uploads and quantizations, `amorsi/micro-sam-*`.

## 2026-12-01

- **Candidate packages** (local only, in gitignored `candidates/`, nothing uploaded or
  indexed). All are AI-generated, use model format 0.5.12 and pass `bioimageio test` with
  the released core 0.11.0 and with dev2 (core 0.12.0); ONNX was tested with
  `--devices CPUExecutionProvider`. Details and open questions are in each `NOTES.md`.
  - `cochlea-ihc-unet2d`: `fedeceri/cochlea-hair-cell-binary-segmentation-unet2d`
    (MONAI U-Net; state dict extracted from the training checkpoint, TorchScript, ONNX).
  - `xenopus-stardist3d-nuclei`: `KapoorLabs-Copenhagen/xenopus-stardist3d-nuclei-mari`
    (Keras 3 rebuild of the `export_TF` head + ONNX, 3D `stardist_postprocessing`; test
    data from BioImage Archive S-BIAD2969, CC0, read by HTTP range requests).
  - `xsoma3d-stardist3d-mice-dgc`: one StarDist3D model of
    `Podtyazhki1337/3d-neurons-segmentation` (mouse DGC); input must be rescaled to the
    standard cell size, documented via axis `scale`.
  - `spotiflow-general`: the original Spotiflow `general` model (weigertlab release 0.6.0)
    instead of the third-party `keejkrej/spotiflow-onnx`; `custom` post-processing for
    spot extraction.
  - `condensatepose`: packaged `rajlab/condensatenet-v1` instead, because
    `rajlab/condensatepose-model` holds untrained weights.
- **Found in `bioimageio.core`:** empty-label assertion in 3D StarDist post-processing and
  CoreML as default ONNX provider on macOS (see open items).
- **Published and indexed** (AI-generated packages, model format 0.5.12; Hub tests pass with
  released core 0.11.0 and dev2 core 0.12.0):
  - [`thefynnbe/cochlea-ihc-unet2d`](models/thefynnbe/cochlea-ihc-unet2d/WORKLOG.md) `1.0`:
    now with the original watershed step as `custom` post-processing (instance labels).
  - [`thefynnbe/xsoma3d-stardist3d-mice-dgc`](models/thefynnbe/xsoma3d-stardist3d-mice-dgc/WORKLOG.md)
    `1.0`: input rescaling to the standard cell size stated in the description.
  - Indexed `main` and `1.0` of both; `count_per_type.model` is now 4.
- **Private upload:** `thefynnbe/condensatenet-v1` `1.0` (not indexed, see README
  "Private repositories").
- **Decisions (maintainer):** `custom` processing only when the spec can't express the logic,
  pure Python with standard dependencies; re-hosting extracted weights is OK if the license
  allows it.
- **Tools:** `candidates/publish_hf.py` (upload + tag) and `candidates/pin_yaml.py` (pinned copy
  with sha256 for this repo), both local.
- **Published and indexed:**
  [`thefynnbe/xenopus-stardist3d-nuclei`](models/thefynnbe/xenopus-stardist3d-nuclei/WORKLOG.md)
  `1.0` (`main` and `1.0`); `count_per_type.model` is now 5.
