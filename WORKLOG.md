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

## 2026-12-07

- **CellMap models (`huggingface.co/cellmap`, 23 repos) surveyed** (AI-generated; review notes in
  `candidates/cellmap-common/NOTES.md`). None is on bioimage.io. Prepared candidate packages (not
  uploaded) for the best small 3D U-Net per target: `mito-aff-resunet-setup-54` (mitochondria
  affinities, 16 nm), `nuc-resunet-setup-56` (nuclei, 128 nm) and `er-resunet-setup-67` (ER, 8 nm).
  Each is a light package (original state dict + `model_def.py` and TorchScript by URL at the
  pinned commit), with an ONNX re-export with dynamic dimensions (the original is fixed to 148³),
  `scale_linear` (x/255·2−1) and `sigmoid`, inputs `92 + 8k`, valid-convolution output
  (`size.offset: -88`), and test data from OpenOrganelle `jrc_mus-liver` (CC BY 4.0). Format 0.5.15.
  Skipped: near duplicates (setups 53, 55, 61, 2D students, `onnx-web-models`), the ~3 GB DaCapo
  and fly-organelle exports (no state dict + code, normalization undocumented), project-specific
  salivary/cerebellum selections; `jrc_mus-livers_*` have no license.
- **Found (`bioimageio.core`):** released 0.12.0 (and the local dev checkout) cannot test
  descriptions with a negative `size.offset`: `AxisSize(min=offset + 1)` raises
  (`axis.py:170`), and blockwise prediction does not support outputs smaller than the input
  block. With the first point patched in a scratch env, all non-blockwise tests pass for all three
  packages and weight formats.
- **Decisions on spec feedback (maintainer):**
  - Points or tables fit into tensors with an `index` axis; no new output type needed.
  - `parent: {url: …}` references a non-bioimage.io original (format 0.5.16, `spec-bioimage-io`
    `dev` `f8906a62`); `base_model_relation` stays unset for packaged models.
  - Whole-sample models: `concatenable: false` on all non-batch input axes (all indexed
    packages already do this). Documented in README guideline 4 and in the `bioimageio.spec`
    input-axis docstrings + JSON schema (`dev`, uncommitted).
  - Post-processing handles the halo itself; no separate required/recommended halo (prefer a
    larger halo when in doubt). README guideline 4; open item for `xsoma3d_instances`.
  - Sample statistics exclude the padding added for the halo; fix in `bioimageio.core` planned
    and implemented separately (see open items).
- **`bioimageio.core`: statistics without halo padding** (developed in a worktree of
  `core-bioimage-io-python` `dev` `14e8854c`, not committed): `Sample.padding` records padding
  added by `Sample.pad` / `PredictionPipeline.apply_input_padding`, is mapped to the outputs
  (`digest_spec.get_output_padding`, following `SizeReference`s and axis `scale`) and reduced by
  `apply_output_cropping`. Sample and dataset statistics read members via
  `get_member_without_padding`. New tests `tests/test_padding_statistics.py` (13 of them fail
  without the fix). StarDist 2D `2.0` with default padding: percentiles now equal the unpadded
  ones, but 21% of the label pixels still differ because `stardist_postprocessing` finds 74
  instead of 65 objects in the padded output (0.7% after matching labels; corrected in the
  model's work log, new open item).
- **Decision (maintainer): input rescaling** is a `bioimageio.core` feature, based on the input
  axes' `scale`; no spec change. Planned `RescaleOp` and a `rescale` option for `predict`
  (TODO note in `core-bioimage-io-python`, uncommitted; see open items).
- **Decisions on spec feedback, continued (maintainer):**
  - File references stay relative to the `bioimageio.yaml` (no package-level `root` field);
    pinned copies keep rewriting URLs with `scripts/pin_yaml.py`.
  - Hashes other than sha256 (md5 from Zenodo): not urgent; TODO note in `bioimageio.spec`.
  - Label outputs: needed, but must not add much overhead; TODO note in `bioimageio.spec` with
    options (infer from data description or post-processing, explicit marker otherwise).
  - Format versions: patch versions are updated on load; the minor version may be kept, the
    latest is recommended (README guideline 3). The `push_to_hub` open item about keeping the
    format version is closed.
- **`bioimageio.core` padding fix applied** to the local `core-bioimage-io-python` checkout
  (uncommitted): full suite in the worktree 1019 passed, 70 skipped; the new tests also pass in
  the checkout.

## 2026-12-08

- **Hub candidate search** (AI-generated; keyword, tool-name and tag searches, ~3,200 hits, checked
  against the bioimage.io collection incl. 24 staged items and this index). New shortlist and
  decisions:
  - **Prepared** (local candidates, nothing uploaded; format 0.5.15; all weight formats pass
    `bioimageio test` with the released core 0.12.0 / spec 0.5.15.0; details in each `NOTES.md`):
    - `candidates/ufish-general`: `GangCaoLab/U-FISH` general model `v1.0-alldata-ufish_c32` (MIT,
      FISH spot detection). Original state dict by URL + two-output ONNX re-export, `custom` spot
      calling (numpy/scipy, identical to U-FISH's). U-FISH's data-dependent input scaling is not
      expressible; min-max chosen after comparing four rules on 56 FISH_spots images (F1 0.928 vs.
      0.932 with U-FISH's own scaling; exact without outlier pixels).
    - `candidates/xenopus-stardist3d-membrane`: `KapoorLabs-Copenhagen/xenopus-stardist3d-membrane-mari`
      (BSD-3), companion of the indexed nuclei model. Works only on 8-plane stacks (z fixed to 8), finds
      only part of the cells, used only in a training script of the paper workflow: ask the author
      before publishing.
    - `candidates/fibsemos-drosophila-follicle-cells`, `candidates/fibsemos-chlamydomonas`: fibsemOS
      nnU-Net v2 2D cryo-FIB models (`sklumpe/*`, CC-BY-4.0, IMP & IMBA). Mirroring, softmax and argmax
      inside the network (probabilities + labels), `zero_mean_unit_variance`, whole-image prediction
      (`concatenable: false`, no halo); short trainings (epoch 73/71). Author Sven Klumpe; cite
      Perez et al., bioRxiv 2026.05.11.724418 v2 (doi:10.64898/2026.05.11.724418), added after review.
  - **Skipped:** `evanalyzer/*` (format copies of bioimage.io models), `vanvalenlab/torch-mesmer`
    (gated, non-commercial, card "in progress"), `vanvalenlab/cellsam`/`cellsam3` (3.5 GB SAM pipeline
    with detector prompting; its segmentation and tracking models could be packaged separately, see
    review), `Owkin-Bioptimus/histoplus` (CC-BY-NC-ND, gated),
    `recursionpharma/OpenPhenom` (non-commercial, feature extractor), `MinTTTTT/omnishim` (no license),
    `mgflast/easymode` (cryo-ET; `global_mad` normalization before rescaling to 10 Å not expressible,
    see review), `pytc/vEM` (j0126-specific supervised reference; must run at its 48 × 96 × 96
    window, which a fixed size can express),
    `AllenInstitute/aind-brain-tissue-segmentation` (trained on slices resized to 1024²; packageable
    with a fixed 1024² input, see review),
    `Podtyazhki1337/cytonucs` (nested, linked instance levels with prompted refinement),
    `technoplasm/instanseg-brightfield-nuclei` (third-party mirror; InstanSeg itself is not on
    bioimage.io: ask the InstanSeg authors to upload their packages there).
  - **Later, if wanted:** `jiyuuchc/ucell` (MIT, flows + cell probability), `grexai/Celltouch` (MIT,
    3D nuclei, paper in preparation), `biohub/DynaCell` (BSD-3, virtual staining, large Lightning
    checkpoints), `csmp-hub/stardist-histo-*` (Apache-2.0, cellseg_models StarDist), U-FISH fine-tuned
    models, `edziocodes/axonsynth` (AGPL-3.0, light-sheet axons).
- **Found (`bioimageio.core` 0.12.0):** whole-sample (non-blocked) `predict()` pads every input by the
  halo (`PredictionPipeline.apply_input_padding`, `_prediction_pipeline.py:430/535`), while the
  reproducibility tests don't (`skip_input_padding=True`, `_resource_tests.py:1194`). Reported as a
  bug, but it is **by design** (review below); only the spec docstring of `InputTensorDescr.pad`
  contradicted it. With instance norm the halo padding changes 5–18% of the fibsemOS labels, so
  those packages have no halo. Also reconfirmed: CoreML/MPS default devices.
- **Review (Fynn Beuttenmueller, 2026-12-08) and follow-up** (AI-generated changes):
  - Halo padding in whole-sample prediction is by design: the test inputs reproduce the test outputs
    without padding; real predictions pad by the halo and crop it. Fixed the `InputTensorDescr.pad`
    and `test_tensor` docstrings and the JSON schema in `spec-bioimage-io` (`dev`, uncommitted).
  - Normalization statistics exclude padded regions (core `dev` `4eff8439`), so "padding after
    preprocessing" is no longer listed as a limitation.
  - Not limitations (by design): halo constraints (keep inference efficient, avoid overly large halos);
    trained input size (fixed `size`) and physical size (`scale` and `unit`); resize to a fixed size
    (describe a fixed 1024² input, the user resizes); lazy `predict()` outputs after the pipeline is
    closed (docstring note added in core `prediction.py`, uncommitted). Third-party dependencies of
    `pytorch_state_dict` weights go into a linked `dependencies` conda environment file: added
    `environment.yaml` to `candidates/ufish-general` (PyTorch, numpy, scipy); both weight formats pass
    again with the released tools.
  - Multi-network prompting pipelines stay a limitation, but CellSAM3's segmentation models (and its
    tracking models separately) could be packaged: next-round candidate, with the AIND brain-tissue model.
  - StarDist 3D with no objects: already fixed on core `dev` (`776f7fa7`) with
    `tests/test_ops_stardist.py::test_stardist_no_objects`; the test passes on `dev` and its 3D case
    fails with 0.12.0 (`AssertionError` at `_ops_stardist.py:237`), so no new test was needed.
  - easymode (`mgflast/easymode` @ `c3d5ac70`, GPL-3.0; code `mgflast/easymode` @ `f428ae24`):
    3D Keras U-Nets (`unet-membrain-groupnorm`, GroupNorm, stride 32; weights-only `.h5` of subclassed
    models, so an ONNX conversion would be needed), plus 2D `.scnm` models run by Ais and denoisers.
    Inference: `global_mad` normalization, (x − mean) / (1.4826 · MAD) with the statistics sampled from
    the central XY region of 32 evenly spaced z-slices, at the native pixel size, then cubic rescaling
    to the model's 10 Å/px, reflect padding to multiples of 32, tiles 160 × 256 × 256 with 32 px
    overlap (zero-padded at the border), optional 16-fold rotation/flip TTA, and linear rescaling of the
    probabilities back. Blockers: no MAD-based scale, and rescaling would have to follow the
    normalization (the planned `RescaleOp`). Legacy `global_std` models (normalization after rescaling)
    would fit `zero_mean_unit_variance` with a 10 Å `scale`, but the Hub models are `global_mad`.
  - `candidates/xenopus-stardist3d-membrane`: not published, because the results of the original
    workflow could not be reproduced with it (finds only part of the cells, not used for the paper's
    membrane segmentation). **Private upload** instead (as for `condensatenet-v1`):
    `thefynnbe/xenopus-stardist3d-membrane` `1.0` (commit `4e0878dc`), not indexed, see README
    "Private repositories". Card from `push_to_hub(..., prep_only_no_upload=True)` (released spec
    0.5.15.0), patched (`base_model`, "Related" link, status note, core >= 0.12.0 + `stardist`,
    missing `![`, packagers). Tested from the Hub tag: the released spec doesn't send the Hub token
    (401 for private repos), so the tag was downloaded with `snapshot_download` and tested with core
    0.12.0 + stardist 0.9.2: `onnx` (CPU) and `keras_hdf5` pass. Local package verified against the
    Hub (`verify_uploaded.py`, all OK) and deleted; build scripts, notes and logs (paths redacted) in
    `build/` on `main` (`65d23ef8`). `scripts/publish_hf.py` now reads the format version for its
    commit message from the yaml (was hard-coded 0.5.12).
  - U-FISH: always clipping at the 99.99th percentile (variant "A") was evaluated and is worse than
    min-max: on the 45 images without outliers it doubles the false positives (549 → 1046; F1 0.932
    vs. 0.943), because U-FISH's "no outlier" test still allows max up to 2 × q99.99: (max − min) /
    (q − min) has median 1.34 (quartiles 1.15–1.52, max 2.22), and the ~27 pixels above q (of 262,144)
    are the brightest spot peaks, which clipping flattens.
  - U-FISH preprocessing switched to the reviewer's scheme: `scale_range(0, 99.99)` → `clip(max=2)` →
    `scale_range(0, 100)` → `scale_linear(255)`. Equal to U-FISH without outliers, outliers capped at
    twice the 99.99th percentile (from the minimum). 56 images: F1 0.930 (min-max 0.928, U-FISH 0.932),
    outlier images 0.878 (0.869, 0.887), spot agreement with U-FISH 0.990 (0.985). Test tensors
    rebuilt (test image identical, 721 spots; sample image 174 → 245 spots, F1 0.819 → 0.890, U-FISH
    0.896); both weight formats pass with the released tools.
  - easymode normalization study (AI subagent; `candidates/easymode-normalization-study/`, results in
    `results.json`/`tables.md`): `ribosome` and `microtubule` models, 4 CZ cryoET Data Portal tomograms
    (10001 S. pombe lamella, 10002 RPE1, 10003 M. pneumoniae, 10518 E. coli; 6.8–13.5 Å), CPU inference on
    a z 256 × 224 × 224 crop at 10 Å with easymode's tiling. Against easymode's own pipeline (center-region
    stats, normalize before rescaling), on the only case with real foreground (10001 ribosome, 5.7%):
    full-volume MAD Dice 0.9991, full-volume std 0.9993, normalize after rescaling 0.9990–0.9993, stats of
    the crop alone 0.9994; mean |Δp| ~1e-4, max |Δp| 0.07–0.14. Centers agree within 0.002 MAD units
    (0.010 for 10518); scales differ by up to 25%, but GroupNorm absorbs scale (×0.5/×2 → Dice ≥ 0.9995),
    while a center shift of ±0.2 MAD costs ~2% Dice. Microtubules not really tested (no foreground in any
    tomogram); several models found nothing on these data. Conclusion: whole-sample `scale: mad` (or
    even `std`) is enough for a test case and for real use; precomputed statistics are not needed.
  - `thefynnbe/xenopus-stardist3d-membrane`: test summaries of the local candidate (paths redacted)
    uploaded to `build/tests/` on `main` (`9372a397`); the local candidate folder is deleted.
  - `zero_mean_unit_variance` with `scale: mad` (requested in review): spec `dev` (kwarg, docs,
    changelog, JSON schema, tests) and core `dev` (`SampleMad`/`DatasetMad` measures, in-memory exact
    or averaged dataset MAD, operator, changelog, `tests/test_mad_normalization.py`), uncommitted.
    Precomputed statistics (e.g. from a center region) go through `fixed_dataset_statistics`.
  - fibsemOS candidates: authors set to Sven Klumpe (Hugging Face account `sklumpe`, co-author of
    the paper), fibsemOS paper added to `cite` and the documentation; formats still validate.
- **`index.json`:** id of `thefynnbe/xsoma3d-nnunet-all-mixed` corrected from
  `huggingface/thefynnbe/…` to `huggingface/bioimage-io/curated/models/thefynnbe/…` (missed when
  it was indexed after the id change); yaml unchanged, so `sha256` and `updated` stay.

## 2026-12-09

- **Dataset card:** `README.md` gets Hub YAML metadata (`pretty_name`, tags, `size_categories`)
  and an explicit viewer config, which fixes the viewer's `FileFormatMismatchBetweenSplitsError`
  (it had guessed a `test` split from the `tests/` folders) and the missing-metadata warning.
  The viewer shows one split, `models`, from `models.jsonl` (19 rows, loads locally with
  `datasets` 5.2.0).
- **Viewer table:** new [`scripts/models_table.py`](scripts/models_table.py) writes
  `models.jsonl`: one row per indexed version (`id` without the curated prefix, `version`,
  `created_at`, `updated`) joined with its latest `gradio-space` test result (status of
  `test_model` and `predict`, `stale`, server versions, first error, link to the full result).
  `remote_test.py` calls it after each run; rerun it after every change to `index.json`.
  Currently 5 of 19 versions have a `gradio-space` result, all passed and not stale. The full
  results can't be shown as a table: the JSON loader takes the schema from the first file and
  fails on extra fields or data-valued dict keys in later files. `datasets` 5.2 `Json` columns
  would work, but only for one-object-per-line files, and Hub viewer support is unverified.
- **Viewer subsets:** `main` (`models_main.jsonl`, 9 rows, default) and `versioned`
  (`models_versioned.jsonl`, the tagged versions, 10 rows) replace the all-versions table
  `models.jsonl`, which is deleted. Both load locally.

## 2026-12-10

- **CellMap candidates re-checked with `bioimageio.core` 0.12.1** (released 2026-12-10, pins
  `bioimageio.spec` 0.5.17.0). The three packages (`candidates/cellmap-*`) now use model format
  0.5.17 with `parent: {url: https://huggingface.co/cellmap/<repo>}`, and their spatial input axes
  are `concatenable: applicable` (InstanceNorm; guideline 4). They validate with spec 0.5.17.0.
  0.12.1 (and core `dev` `0b01ddfc`) still sets `AxisSize(min=offset + 1)` (`axis.py:170`), so every
  model test fails on the negative size offset. With that line patched in a scratch env, all tests
  pass for all weight formats (blockwise along the batch axis only) and whole-sample `predict`
  reproduces the test outputs; spatially tiled `predict` still fails (outputs smaller than their
  input blocks). Still not publishable with released tools.
- **Guideline 3 updated** to `bioimageio.core` 0.12.1 → `bioimageio.spec==0.5.17.0`, model format
  0.5.17 (spec 0.5.16.0 and 0.5.17.0 released 2026-12-08). The exception example (`blockwise` flag of
  `custom` processing) is released now; `parent: {url: …}` (format 0.5.16) no longer needs the
  `links` workaround.
- **Re-tested [`xsoma3d-nnunet-all-mixed`](models/thefynnbe/xsoma3d-nnunet-all-mixed/WORKLOG.md)**
  (format 0.5.16) with the released tools: the pinned `1.0` copy passes for all three weight formats
  with core 0.12.1 / spec 0.5.17.0 (local). On the `gradio-space` (now core 0.12.1) both copies fail,
  because the Space lacks `dynamic_network_architectures` for the `pytorch_state_dict`
  architecture (open item); results in `tests/gradio-space.json`, viewer tables regenerated.
- **`GradioModelAdapter.test()` swallowing errors fixed** (core `dev` `400e151c`): `test()` and
  `load()` raise the server error of the attempt with the model uploaded (`load()` also logged the
  package length instead of the error), and the Gradio server's `test_model` no longer loads a
  model adapter for the default weight format before testing. Unit tests updated/added (32 pass),
  pyright clean, changelog `0.12.2 (not yet released)`. Checked end-to-end with a local server
  (`gradio-local-dev2`) without `dynamic_network_architectures`: the summary for
  `xsoma3d-nnunet-all-mixed` `1.0` reports `torchscript` and `onnx` passing and the
  `pytorch_state_dict` import error. Server `predict` still fails: `create_model_adapter` doesn't
  fall back for load-time errors (open item).

## 2026-12-11

- **GitHub repository and CI:** the repository is now developed on GitHub at
  [`bioimage-io/curated`](https://github.com/bioimage-io/curated), starting from the Hub's
  history. [`sync.yml`](.github/workflows/sync.yml) uploads it to the Hugging Face dataset with
  [`huggingface/hub-sync`](https://github.com/huggingface/hub-sync) (`v0.3.0`): one upload commit
  per sync, so the dataset's history differs from GitHub's from now on. Push to GitHub only; the
  sync overwrites direct changes on the Hub.
  [`test.yml`](.github/workflows/test.yml) re-tests every version whose `gradio-space` result is
  out of date (missing, stale, older than 7 days, or from another commit of the Space), so each
  update of the `bioimage-io-gradio-server` Space is tested within 12 hours, with a client that
  matches the Space's `bioimageio.core`/`gradio_client`. Helpers: [`scripts/ci.py`](scripts/ci.py).
  See README, "CI and sync". Not active until the `HF_TOKEN` secret is set (open item).
- **Test results** record the commit the Space runs (`server_commit`), also a new column of the
  viewer tables.
- **Checked locally:** a Python 3.13 venv with exactly the client requirements CI derives (core
  0.12.1, gradio_client 2.7.2) against Space `c45663a2`. `stardist-2d-versatile-fluo` `2.0`
  passes. [`cochlea-ihc-unet2d`](models/thefynnbe/cochlea-ihc-unet2d/WORKLOG.md) `1.0` passes
  `test_model`, but remote `predict` fails: the remote pipeline can't serialize its `custom`
  post-processing (open item). Simulated with local repositories: the report (regression,
  work log rows) and the push loop (rebase onto a conflicting viewer table). Both workflows pass
  `actionlint` 1.7.12.

## 2026-12-16

- **CI fix:** `test.yml` failed with `KeyError: 'sha'` in `scripts/ci.py select` while the Space
  slept: the runtime of a sleeping Space has no `sha`. The new helper `space_commit` then takes the
  latest commit of the Space repo, which the Space has built and runs when it wakes up. After waking
  the Space, `select` re-reads the commit from the runtime and re-selects if it differs.
  `remote_test.py` uses the same helper. Checked against the sleeping Space: commit `c45663a2`
  (the last tested one), nothing selected.
