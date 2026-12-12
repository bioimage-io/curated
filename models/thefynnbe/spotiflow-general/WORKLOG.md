# Work log: `thefynnbe/spotiflow-general`

bioimage.io package of the Spotiflow `general` (2D) pretrained Spotiflow model by Albert Dominguez Mantes and
Martin Weigert (weigertlab). AI-generated package. Hub repo:
<https://huggingface.co/thefynnbe/spotiflow-general>.

## `main` updates

The `main` copy references files at the full commit that `main` pointed to at the time of the
update. It does not follow `main`.

| Date (UTC) | Pinned commit | Same package as | Note |
| --- | --- | --- | --- |
| 2026-12-01 | [`7c1d0e79`](https://huggingface.co/thefynnbe/spotiflow-general/commit/7c1d0e798dc22e175cb4406074c2df647da9784d) | `1.0` | first upload |

2026-12-01: `build/` (AI-generated build scripts and review notes) added to `main` in commit
[`93e6e781`](https://huggingface.co/thefynnbe/spotiflow-general/commit/93e6e7812316643efc3d7d27af371ff246e1602b). The package files are unchanged, so
the `main` copy was not re-pinned. It also holds `build/common/`: the shared build, benchmark and check scripts, the sources of the
custom step and wrapper, the 2D benchmark results and the common notes.

## Versions

### `1.0` (2026-12-01, Hub commit `7c1d0e79`)

- Model format 0.5.12.
- Original weights: `general` of weigertlab/spotiflow-models release 0.6.0 (BSD-3-Clause),
  `best.pt` extracted unchanged from `general.zip` and re-hosted (license allows it; approved by
  the maintainer on 2026-12-01). Architecture: `spotiflow_wrapper.py` (subclass of the Spotiflow
  network returning plain tensors; needs `spotiflow==0.6.5`). TorchScript and ONNX derived.
- Preprocessing `scale_range` 1–99.8 (Spotiflow default). Outputs: `heatmap` (sigmoid of the
  highest-resolution heatmap) and `spots` (4 channels at each spot pixel: id, probability,
  sub-pixel offsets) from the `custom` step `spotiflow_spots.py` (numpy/scipy only), with the
  model's threshold 0.5. Matches `Spotiflow.predict` exactly (heatmap, flow, points, probabilities).
- Input y/x `min 144, step 16`, halo 64 (Spotiflow's tile overlap).
- Test data: `img_hybiss_2d.tif` from the Spotiflow repository (BSD-3).
- Chosen over the other 2D models by a benchmark on the authors' held-out test splits:
  best or near-best everywhere; `hybiss`, `synth_complex` skipped and `fluo_live` dropped (only
  +0.01–0.02 F1 on its small own test sets). Related: `keejkrej/spotiflow-onnx` (third-party
  ONNX export of the same weights) is in `links`.
- Uploaded with `scripts/publish_hf.py`; model card generated with
  `push_to_hub(..., prep_only_no_upload=True)` and patched (spec/core versions, missing `![`,
  "Related" link).

## Tests

| Date (UTC) | Version | Setup | Result |
| --- | --- | --- | --- |
| 2026-12-01 | `1.0` | local package, released core 0.11.0 and dev2 core 0.12.0 | passed, all 3 weight formats (ONNX with `--devices CPUExecutionProvider`; state dict in env clones with `spotiflow` 0.6.5) |
| 2026-12-01 | `1.0` | Hub tag URL, released core 0.11.0 and dev2 core 0.12.0 | passed, all 3 weight formats (ONNX with `--devices CPUExecutionProvider`; state dict in env clones with `spotiflow` 0.6.5) |
| 2026-12-01 | `1.0` | pinned copy in this repo, released spec 0.5.12.0 | valid (IO and hash checks) |
| 2026-12-12 | `1.0`, `main` | `gradio-space` CI ([run](https://github.com/bioimage-io/curated/actions/runs/48988107266)), Space commit `c45663a2` | test_model error, predict error: server returned no validation summary |
