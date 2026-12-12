# Work log: `thefynnbe/xenopus-stardist3d-nuclei`

bioimage.io package of the VollSeg StarDist 3D model `nuclei_xenopus_mari` by Varun Kapoor
(<https://huggingface.co/KapoorLabs-Copenhagen/xenopus-stardist3d-nuclei-mari>, commit
`6bba9e48`, BSD-3-Clause), used in Tolonen et al., Mol Syst Biol 2026. AI-generated package.
Hub repo: <https://huggingface.co/thefynnbe/xenopus-stardist3d-nuclei>.

## `main` updates

The `main` copy references files at the full commit that `main` pointed to at the time of the
update. It does not follow `main`.

| Date (UTC) | Pinned commit | Same package as | Note |
| --- | --- | --- | --- |
| 2026-12-01 | [`a77135ce`](https://huggingface.co/thefynnbe/xenopus-stardist3d-nuclei/commit/a77135cedd7ae60632aeff5502acecf3f859ac1e) | `1.0` | first upload |

2026-12-01: `build/` (AI-generated build scripts and review notes) added to `main` in commit
[`10a82922`](https://huggingface.co/thefynnbe/xenopus-stardist3d-nuclei/commit/10a82922a05d4a6c611014bd07f3aa2712c1d94f). The package files are unchanged, so
the `main` copy was not re-pinned.

2026-12-04: model card (`README.md`) gets `base_model: KapoorLabs-Copenhagen/xenopus-stardist3d-nuclei-mari` in commit
[`3fdcfee8`](https://huggingface.co/thefynnbe/xenopus-stardist3d-nuclei/commit/3fdcfee837031f18a184328ceb441850976e82fb), so the Hub links the original
repo in its model tree. The Hub infers the relation `quantized` (its usual label for format
conversions; the weights are not quantized). README-only, not re-pinned.

## Versions

### `1.0` (2026-12-01, Hub commit `a77135ce`)

- Model format 0.5.12. Weights:
  - `keras_hdf5`: original weights (`weights_best.h5` + `config.json`) saved as a full Keras
    3.15 model with the output head of `StarDist3D.export_TF` (needs TF 1.x, so rebuilt)
  - `onnx` (tf2onnx 1.17, opset 17, dynamic dims), derived
- Preprocessing `scale_range` 1–99.8 over z, y, x (legacy VollSeg default; the current
  `kapoorlabs_vollseg` passes raw intensities, see the package documentation).
- Post-processing `stardist_postprocessing` 3D: thresholds 0.6728 / 0.3, 96 rays, anisotropy
  (2.43, 1, 1), `grid: [1,1,1]`, `b: [[2,2],[4,4],[4,4]]` (= stardist's `b=2` on the 1×2×2
  grid). Identical to stardist `predict_instances` on the test input (107 nuclei).
- Input z `min 8, step 4`, y/x `min 128, step 8`, halo 48 in y/x, none in z.
- Test/sample tensors: BioImage Archive S-BIAD2969 (CC0), Exp3 merged TIFF, t=150, nuclear
  channel, read by HTTP range requests (12 × 256 × 256 and 12 × 512 × 512 crops).
- Authors: Varun Kapoor. Mari Tolonen and the other paper authors are credited via `cite`; the
  maintainer decided on 2026-12-01 not to list her as a model author, since nothing shows she
  authored the model itself.
- Uploaded with `upload_folder` + `create_tag`; model card generated with
  `push_to_hub(..., prep_only_no_upload=True)` and patched as for `cochlea-ihc-unet2d`.

## Tests

| Date (UTC) | Version | Setup | Result |
| --- | --- | --- | --- |
| 2026-12-01 | `1.0` | local package, released core 0.11.0 and dev2 core 0.12.0 | passed, both weight formats (ONNX with `--devices CPUExecutionProvider`) |
| 2026-12-01 | `1.0` | Hub tag URL, released core 0.11.0 and dev2 core 0.12.0 | passed, both weight formats (same) |
| 2026-12-01 | `1.0` | pinned copy in this repo, released core 0.11.0 | passed (`onnx` on CPU, IO and hash checks) |
| 2026-12-12 | `1.0`, `main` | `gradio-space` CI ([run](https://github.com/bioimage-io/curated/actions/runs/48988107266)), Space commit `c45663a2`, core 0.12.1 / spec 0.5.17.0 | test_model passed, predict passed |
