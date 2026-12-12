# Work log: `thefynnbe/spotiflow-synth-3d`

bioimage.io package of the Spotiflow `synth_3d` (3D) pretrained Spotiflow model by Albert Dominguez Mantes and
Martin Weigert (weigertlab). AI-generated package. Hub repo:
<https://huggingface.co/thefynnbe/spotiflow-synth-3d>.

## `main` updates

The `main` copy references files at the full commit that `main` pointed to at the time of the
update. It does not follow `main`.

| Date (UTC) | Pinned commit | Same package as | Note |
| --- | --- | --- | --- |
| 2026-12-01 | [`8d067e6b`](https://huggingface.co/thefynnbe/spotiflow-synth-3d/commit/8d067e6b9695afac35448526df6456cc429394d0) | `1.0` | first upload |

2026-12-01: `build/` (AI-generated build scripts and review notes) added to `main` in commit
[`67a20d3d`](https://huggingface.co/thefynnbe/spotiflow-synth-3d/commit/67a20d3d53390ee80b4ae464041574bb1677661b). The package files are unchanged, so
the `main` copy was not re-pinned. The shared scripts are in `build/common/` of `thefynnbe/spotiflow-general`.

## Versions

### `1.0` (2026-12-01, Hub commit `8d067e6b`)

- Model format 0.5.12.
- Original weights: `synth_3d` of weigertlab/spotiflow-models release 0.6.0 (BSD-3-Clause),
  `best.pt` re-hosted unchanged; architecture `spotiflow_wrapper.py`; TorchScript and ONNX
  derived.
- Outputs at half resolution (output axes `scale: 2`), `heatmap` and `spots` as for `general`
  (threshold 0.3, grid 2×2×2). Matches `Spotiflow.predict` exactly.
- Input z/y/x `step 32`, min (32, 96, 96). Halo 4 (z) / 16 (y, x) output px, smaller than
  Spotiflow's 64 input px tile context, so that stacks with 32–64 planes stay valid (in-plane
  heatmap difference ≤ 2e-3). Accepted by the maintainer; noted in the output descriptions.
- Test data: `img_synth_3d.tif` from the Spotiflow repository (BSD-3).
- Uploaded with `scripts/publish_hf.py`; model card generated with
  `push_to_hub(..., prep_only_no_upload=True)` and patched (spec/core versions, missing `![`,
  "Related" link).

## Tests

| Date (UTC) | Version | Setup | Result |
| --- | --- | --- | --- |
| 2026-12-01 | `1.0` | local package, released core 0.11.0 and dev2 core 0.12.0 | passed, all 3 weight formats (same setup as `spotiflow-general`) |
| 2026-12-01 | `1.0` | Hub tag URL, released core 0.11.0 and dev2 core 0.12.0 | passed, all 3 weight formats (same setup as `spotiflow-general`) |
| 2026-12-01 | `1.0` | pinned copy in this repo, released spec 0.5.12.0 | valid (IO and hash checks) |
| 2026-12-12 | `1.0`, `main` | `gradio-space` CI ([run](https://github.com/bioimage-io/curated/actions/runs/48988107266)), Space commit `c45663a2` | test_model error, predict error: server returned no validation summary |
