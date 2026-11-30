# Work log: `thefynnbe/stardist-2d-versatile-fluo`

Re-export of the official StarDist 2D versatile fluo model
([Zenodo 10.5281/zenodo.6348085](https://zenodo.org/records/6348085)) to ONNX with dynamic
input size. AI-generated package. Hub repo:
<https://huggingface.co/thefynnbe/stardist-2d-versatile-fluo>.

## `main` updates

The `main` copy references files at the full commit that `main` pointed to at the time of the
update. It does not follow `main`.

| Date (UTC) | Pinned commit | Same package as | Note |
| --- | --- | --- | --- |
| 2026-11-30 | [`28e35230`](https://huggingface.co/thefynnbe/stardist-2d-versatile-fluo/commit/28e352309160de476f81d090d926755549804334) | `2.0` | first pinned update; commit only changes the landing-page README |

## Versions

### Predecessor: `yzx9/stardist-2d-versatile-fluo-onnx` (2026-11-30, removed)

- Indexed briefly as the first StarDist entry. The ONNX graph has a fixed 512×512 input: a
  fixed declared shape *and* hard-coded `Reshape`/`Resize` constants. So the 384×384
  Zenodo test tensors didn't fit, and generated test tensors were needed.
- Superseded by this repo the same day and removed from this repo and the index.
- Linked from this repo's Hub landing page ("Related" under "Model Sources").

### `1.0`, `1.1` (2026-11-30)

- ONNX re-export of the Zenodo `TF_SavedModel.zip`:
  - tf2onnx 1.17.0, opset 16, dynamic batch and spatial dimensions
  - runs on any size that is a multiple of 16
  - matches TensorFlow to within ~6e-5
- Description:
  - input `size: {min: 208, step: 16}`, output `halo: 96`
  - `scale_range` preprocessing (percentiles 1 to 99.8)
  - the ONNX weights have the TF weights as `parent`
  - tensors, cover and TF weights are referenced from Zenodo (light package)
- Published with `push_to_hub`. `1.1` adds the `cite` of the Zenodo release and per-weights
  `authors`.
- Known gaps, both fixed in `2.0`:
  - model format 0.5.15, which the released core 0.11 can't load
  - no `stardist_postprocessing`
- `1.0` was removed from the index as redundant with `1.1`. The Hub tag is kept.

### `2.0` (2026-11-30, Hub commit `a4f43a3c`)

- Output `labels` (int32 instance labels) with `stardist_postprocessing`:
  - `prob_threshold: 0.479071463157368`, `nms_threshold: 0.3`, `n_rays: 32`, `grid: [1, 1]`
  - `grid: [1, 1]` because the exported network upsamples its 2×2-grid output to full
    resolution
  - `b: 2`, from the `excludeBoundary` of the original Fiji macro
- Model format 0.5.12, which loads with the released core 0.11.0.
- New tensors `test_output_labels.npy` and `sample_output_labels.tif`:
  - generated with `stardist` 0.9.2 from the Zenodo TF reference outputs
  - 65 nuclei
  - agree with NMS on the 2×2 grid (F1 1.0, mean IoU 0.998)
- `bioimageio test` passes for both weight formats with core 0.12.0 (dev2) and with the
  released core 0.11.0.
- Uploaded with `upload_folder` + `create_tag`, because `push_to_hub` would re-serialize the
  description as format 0.5.15. `push_to_hub` was used only to generate the model card.

## Tests

| Date (UTC) | Version | Server | Result |
| --- | --- | --- | --- |
| 2026-11-30 | `2.0` | `bioimage-io/bioimage-io-gradio-server` (core 0.11.0), `/test_model` | passed |
| 2026-11-30 | `2.0` | same, remote `predict` with dev2 (core 0.12.0) client | not run: client/server protocol mismatch |
