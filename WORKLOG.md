# Work log

Chronological record of changes to the descriptions in this repository.
Open items are tracked in [README.md](README.md#open-items).

## 2026-11-30

**`thefynnbe/ambitious-sloth`** (HyLFM-Net, light-field reconstruction)

- Added `models/thefynnbe/ambitious-sloth/main` and `.../1.3`: copies of the Hub
  `package/bioimageio.yaml` with all relative file references replaced by `resolve` URLs
  into the respective revision. Verified that all files exist on the Hub and that their
  sha256 values match.
- Removed the `config.bioimageio.thumbnails` entry, which referenced a
  `cover.thumbnail.png` that doesn't exist in either revision.
- Added both versions to `index.json`. `created_at` is the date of the revision's
  commit on the Hub. Also fixed the id typo `ambitous` → `ambitious`.
- Not added: the Hub repo also has a `1.2` tag and a `draft` branch.

**`yzx9/stardist-2d-versatile-fluo-onnx`** (StarDist 2D versatile fluo, ONNX)

- Added `models/yzx9/stardist-2d-versatile-fluo-onnx/main`. The Hub repo only contains
  an ONNX file converted from the official StarDist Zenodo release
  ([10.5281/zenodo.6348085](https://zenodo.org/records/6348085)).
- Its ONNX graph has a fixed 512×512 input (declared shape *and* hard-coded `Reshape`
  and `Resize` constants), so the 384×384 Zenodo test tensors don't fit. Test tensors
  were generated (reflect-padded Zenodo input → ONNX output) and stored next to the
  yaml.
- **Superseded** by the re-export below and removed from this repo and the index
  (together with its generated test tensors) on the same day.

**`thefynnbe/stardist-2d-versatile-fluo`** (re-export of the Zenodo StarDist model;
AI-generated package)

- Re-exported the Zenodo `TF_SavedModel.zip` to ONNX with tf2onnx 1.17.0 (opset 16)
  with dynamic batch and spatial dimensions. Runs on any size that is a multiple of 16
  and matches TensorFlow to within ~6e-5.
- Description: input `size: {min: 208, step: 16}`, output size references the input
  with `halo: 96`, `scale_range` (percentiles 1 to 99.8) preprocessing. Test and
  sample tensors, the cover and the TensorFlow weights are referenced from Zenodo
  (light package). The ONNX weights have the TensorFlow weights as `parent`.
- Published to <https://huggingface.co/thefynnbe/stardist-2d-versatile-fluo> with
  `push_to_hub` (light package): `1.0`, then `1.1` (added `cite` of the Zenodo release
  and per-weights `authors`). Marked as AI-generated (description prefix,
  `ai-generated` tag, `packaged_by`, weights `authors`, documentation notice). Both
  weight formats pass `bioimageio test` when loaded from the Hub.
- Added `models/thefynnbe/stardist-2d-versatile-fluo/{1.0,1.1,main}` (copies of each
  revision's `package/bioimageio.yaml` with the package-relative `README.md` and ONNX
  references replaced by `resolve` URLs into that revision) and replaced the `yzx9`
  entry in `index.json` with these three versions. Validated with IO checks (all
  hashes); `1.1` passes `bioimageio test` for both weight formats.
- Known gaps against the guidelines in README.md:
  - uses model format 0.5.15 (written with the development spec), which the latest
    released `bioimageio.core` (0.11.0, model format 0.5.12) cannot load
  - doesn't include `stardist_postprocessing` (thresholds are only in
    `config.stardist`)

  Both are fixed in `2.0` (below).

**`thefynnbe/stardist-2d-versatile-fluo` 2.0** (with `stardist_postprocessing`;
AI-generated package)

- Published `2.0` to the Hub
  ([commit a4f43a3c](https://huggingface.co/thefynnbe/stardist-2d-versatile-fluo/commit/a4f43a3c0d19a2c7ba39fe927ed3d0aab08446d4),
  tag `2.0`, now also `main`).
- New output `labels` (int32 instance labels) with `stardist_postprocessing`:
  `prob_threshold: 0.479071463157368`, `nms_threshold: 0.3`, `n_rays: 32`,
  `grid: [1, 1]`, `b: 2`.
  - The exported network upsamples its 2×2-grid output to full resolution, hence the
    1×1 grid.
  - `b: 2` is the `excludeBoundary` of the original Fiji post-processing macro
    (`stardist_postprocessing.ijm` on Zenodo).
- Uses model format **0.5.12**, which supports `stardist_postprocessing` and loads with
  the released `bioimageio.core` 0.11.0. Guideline 3 was updated accordingly.
- New test and sample outputs: `test_output_labels.npy` and `sample_output_labels.tif`.
  - Stored in the Hub package. The other tensors, the cover and the TF weights are still
    referenced from Zenodo.
  - Generated with the `stardist` package (0.9.2) from the Zenodo TensorFlow reference
    outputs, independently of bioimageio.core. Both contain 65 nuclei, because the
    Zenodo sample input is the same image as the test input.
  - NMS on the 2×2 grid, as `StarDist2D.predict_instances` does it, gives the same 65
    nuclei (F1 1.0, mean IoU 0.998).
- `bioimageio test` passes for both weight formats with exact label agreement.
  Environments:
  - bioimageio.core 0.12.0 (dev2), including blockwise prediction
  - released bioimageio.core 0.11.0 / spec 0.5.12.0 (scratch conda env)

  Tested for the local package, the Hub package (`huggingface/…/2.0`), and the entries
  in this repo.
- The released spec 0.5.12.0 fails every validation with pydantic 2.14
  (`'index_key' is expected to be an integer or a string` in
  `package_file_descr_serializer`). It works with pydantic 2.13.5.
- Uploaded with `HfApi.upload_folder` and `create_tag`, not with `push_to_hub`.
  - `push_to_hub` re-serializes the description as format 0.5.15 and copies all remote
    files into the package, so it was only used to generate the model card and images
    (`prep_only_no_upload=True`).
  - Two fixes to the card:
    - version requirement: spec ≥ 0.5.12.0 / core ≥ 0.11.0 instead of spec ≥ 0.5.15.0
    - a missing `![` for the output sample image, which is a template bug at
      `spec-bioimage-io/src/bioimageio/spec/_hf_card.py:280`
- Added `models/thefynnbe/stardist-2d-versatile-fluo/2.0` and regenerated `.../main`.
  The old `main` copy pinned hashes of the 1.1 files at Hub `main`, which the upload
  replaced. Both copies are made like the earlier ones: the package-relative README,
  ONNX and label tensors are replaced by `resolve` URLs. Updated `index.json`
  (`main` and new `2.0`, `created_at` 2026-11-30T21:38:14Z).
- Removed the redundant `1.0` from this repo and `index.json`. `1.1` differs from it
  only in metadata (`cite` of the Zenodo release, per-weights `authors`). The `1.0`
  tag on the Hub is kept. Indexed versions are now `main` (= `2.0`), `2.0` and `1.1`.

**`bioimageio.spec` fix** (local `spec-bioimage-io` repo, `dev` branch, uncommitted)

- `load_description("huggingface/<user>/<repo>/<version>")` mapped versions to
  `v<version>` revisions, while `push_to_hub` (and all existing repos) use unprefixed
  tags. The resolver now uses the version as-is (new helper
  `resolve_huggingface_source`, with tests and a changelog entry for 0.5.15.1).
