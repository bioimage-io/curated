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
- **Cleanup of published candidates:** local package files checked against the Hub
  (`scripts/verify_uploaded.py`, all identical) and deleted. Build scripts, review notes and
  build reports are in `build/` on `main` of `thefynnbe/cochlea-ihc-unet2d`,
  `xenopus-stardist3d-nuclei`, `xsoma3d-stardist3d-mice-dgc` and (private)
  `condensatenet-v1`, with local paths redacted; tags untouched, `main` copies not re-pinned
  (package unchanged). The local `xsoma3d-stardist3d-mice-dgc` folder is kept until the
  XSoma3D follow-up work no longer needs its scripts. Helper scripts moved to `scripts/`
  (`publish_hf.py`, `pin_yaml.py`, `verify_uploaded.py`).
- **Spotiflow published and indexed** (original weigertlab models, release 0.6.0, BSD-3;
  `best.pt` re-hosted, `custom` spot detection in numpy/scipy):
  [`thefynnbe/spotiflow-general`](models/thefynnbe/spotiflow-general/WORKLOG.md),
  [`thefynnbe/spotiflow-synth-3d`](models/thefynnbe/spotiflow-synth-3d/WORKLOG.md) and
  [`thefynnbe/spotiflow-smfish-3d`](models/thefynnbe/spotiflow-smfish-3d/WORKLOG.md) (parent:
  `synth_3d`), each `main` and `1.0`; `count_per_type.model` is now 8. Selection by a benchmark
  on the authors' held-out test splits: `hybiss` (worse than `general` everywhere) and
  `synth_complex` (fails on real data) skipped, `fluo_live` dropped (+0.01–0.02 F1 on small
  own test sets only). `scripts/pin_yaml.py` now accepts existing matching `sha256` lines.
- **Cleanup of the Spotiflow candidates:** local package files checked against the Hub and
  deleted; per-model build scripts and notes in `build/` on each repo's `main`, the shared
  `spotiflow-common` folder once in `build/common/` of `thefynnbe/spotiflow-general` (local
  paths replaced by required environment variables); test summaries deleted (results in the
  work logs).

## 2026-12-04

- **`base_model` in the Hub model cards** (`README.md` on `main` only; packages, tags and the
  pinned copies here unchanged): the wrappers now link the Hub repo their weights come from,
  so it shows on the model page and in the model tree.
  - [`cochlea-ihc-unet2d`](models/thefynnbe/cochlea-ihc-unet2d/WORKLOG.md) →
    `fedeceri/cochlea-hair-cell-binary-segmentation-unet2d`
  - [`xenopus-stardist3d-nuclei`](models/thefynnbe/xenopus-stardist3d-nuclei/WORKLOG.md) →
    `KapoorLabs-Copenhagen/xenopus-stardist3d-nuclei-mari`
  - [`xsoma3d-stardist3d-mice-dgc`](models/thefynnbe/xsoma3d-stardist3d-mice-dgc/WORKLOG.md) →
    `Podtyazhki1337/3d-neurons-segmentation`
  - `condensatenet-v1` (private) → `rajlab/condensatenet-v1`

  The Hub infers the relation `quantized` for these, its usual label for format
  conversions. [`spotiflow-smfish-3d`](models/thefynnbe/spotiflow-smfish-3d/WORKLOG.md)
  already had `base_model: thefynnbe/spotiflow-synth-3d` from its `parent`, but was also
  inferred as `quantized`. It now sets `base_model_relation: finetune`. No `base_model` for
  `stardist-2d-versatile-fluo` (re-exported from the Zenodo release, not from
  `yzx9/stardist-2d-versatile-fluo-onnx`), `spotiflow-general` and `spotiflow-synth-3d`
  (GitHub release; `keejkrej/spotiflow-onnx` is only linked) or `ambitious-sloth`. README
  guideline "Reference the found repo in the new upload" updated.
- **Decision (maintainer):** leave `base_model_relation` unset for wrappers and format
  conversions. The Hub rejects other values such as `wrapper` (only `adapter`, `merge`,
  `quantized` and `finetune` are allowed), and `adapter` would mean add-on weights that need
  the base model.

## 2026-12-07

- **Index ids point to this dataset:** `index.json` ids changed from
  `huggingface/<user>/<repo>` to `huggingface/bioimage-io/curated/models/<user>/<repo>`
  for all 8 models. With `bioimageio.spec` the old ids resolved to the original
  `bioimageio.yaml` in the Hub model repo, not to the curated copy here. Updated the README
  schema and `scripts/remote_test.py` (`ID_PREFIX`). The `bioimageio.yaml` files are
  unchanged, so `sha256` and `updated` stay as they are. The `bioimageio.spec` resolver
  doesn't support the new form yet (open item).
- **`bioimageio.spec` resolver for index ids** (local `spec-bioimage-io`, `dev`, uncommitted):
  `huggingface/bioimage-io/curated/models/<user>/<repo>[/<version>]` now resolves to
  `models/<user>/<repo>/<version>/bioimageio.yaml` on the dataset's `main` (no version →
  `main`). New setting `huggingface_curated_http_pattern`, tests, changelog 0.5.16.0.
  Loading `.../ambitious-sloth/1.3` and `.../stardist-2d-versatile-fluo` from the Hub works.

## 2026-12-07

- **Model format rule:** `bioimageio.core` 0.12.0 is released and pins `bioimageio.spec`
  0.5.15.0, so new packages use format 0.5.15 (README guideline 3, decided by the maintainer).
  Exception added: packages that need a feature only the development versions implement.
- **Published and indexed:**
  [`thefynnbe/xsoma3d-nnunet-all-mixed`](models/thefynnbe/xsoma3d-nnunet-all-mixed/WORKLOG.md)
  `1.0` (`main` and `1.0`), nnU-Net v2 trained on all XSoma3D sets. Model format 0.5.16 with
  `blockwise: false` for the instance post-processing (core support staged locally by the
  maintainer); tested with the development tools only. `count_per_type.model` is now 9.
- **Other XSoma3D models:** remaining nnU-Net variants (near duplicates or transfer
  experiments), 3D U-Net, Cellpose 3, Cellpose-SAM, micro-SAM and the other StarDist variants
  skipped (weaker or not representable); the StarDist `noaug` package stays as is.
- **Found:** core applies post-processing before cropping the halo padding (open item).
- **Cleanup:** local package files of `xsoma3d-nnunet-all-mixed` checked against the Hub and
  deleted; build and check scripts, review notes, check results and the summary of skipped
  XSoma3D models in `build/` on the repo's `main`. `candidates/` is empty.
- **Renamed the dataset** `bioimage-io/descriptions` → `bioimage-io/curated`
  (`HfApi().move_repo`), so index ids read `huggingface/bioimage-io/curated/models/<user>/<repo>`
  and make clear that the dataset holds descriptions curated by the bioimage.io team. Updated
  ids and `source` URLs in `index.json`, README, `scripts/remote_test.py`, the git remote and
  the `bioimageio.spec` resolver. The Hub redirects the old name.
