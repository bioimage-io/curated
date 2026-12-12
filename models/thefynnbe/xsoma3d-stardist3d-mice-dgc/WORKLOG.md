# Work log: `thefynnbe/xsoma3d-stardist3d-mice-dgc`

bioimage.io package of the XSoma3D StarDist3D model `stardist_mice_neurons_dodt_noaug_final`
(<https://huggingface.co/Podtyazhki1337/3d-neurons-segmentation>, commit `16b28bf6`, MIT) by
Maiurov et al. AI-generated package. Hub repo:
<https://huggingface.co/thefynnbe/xsoma3d-stardist3d-mice-dgc>.

## `main` updates

The `main` copy references files at the full commit that `main` pointed to at the time of the
update. It does not follow `main`.

| Date (UTC) | Pinned commit | Same package as | Note |
| --- | --- | --- | --- |
| 2026-12-01 | [`3a027da2`](https://huggingface.co/thefynnbe/xsoma3d-stardist3d-mice-dgc/commit/3a027da207447a6fa7f33ce533b323058866f7c1) | `1.0` | first upload |

2026-12-01: `build/` (AI-generated build scripts and review notes) added to `main` in commit
[`406b6dd7`](https://huggingface.co/thefynnbe/xsoma3d-stardist3d-mice-dgc/commit/406b6dd7dab3950077f7e0da0be73dbd8b4b82e2). The package files are unchanged, so
the `main` copy was not re-pinned.

2026-12-04: model card (`README.md`) gets `base_model: Podtyazhki1337/3d-neurons-segmentation` in commit
[`195466ac`](https://huggingface.co/thefynnbe/xsoma3d-stardist3d-mice-dgc/commit/195466ac007f203e57fceac5da27375a9ee55b27), so the Hub links the original
repo in its model tree. The Hub infers the relation `quantized` (its usual label for format
conversions; the weights are not quantized). README-only, not re-pinned.

## Versions

### `1.0` (2026-12-01, Hub commit `3a027da2`)

- Model format 0.5.12. Weights:
  - `keras_hdf5`: original weights (`weights_best.h5` + `config.json`) saved as a full Keras
    3.15 model with the output head of `StarDist3D.export_TF` (prob upsampled with a stride-grid
    transposed conv of ones, dist with nearest-neighbour upsampling), because `export_TF` needs
    TF 1.x
  - `onnx` (tf2onnx 1.17, opset 17, dynamic dims), derived
- **Input must be rescaled** so somata are about 4 × 29 × 29 voxels, as in the original
  pipeline (`neuroseg/methods.py`). For mouse DGC: factors 0.4095, 0.1999, 0.2412 (z, y, x);
  stated on the axes as `scale` 2.442, 0.575, 0.477 µm and in the documentation. The maintainer
  approved this on 2026-12-01.
- Preprocessing `scale_range` 1–99.8 over z, y, x. Post-processing `stardist_postprocessing`
  3D: thresholds from `thresholds.json` (0.6608 / 0.4), 128 rays, anisotropy (7, 1, 1),
  `grid: [1,1,1]`, `b: [[2,2],[8,8],[8,8]]` (= stardist's `b=2` on the 1×4×4 grid).
- Input z `min 8, step 4`, y/x `min 144, step 16`, halo 64 in y/x, none in z.
- Test/sample tensors: XSoma3D test-split stack `mice_neurons_dodt/.../dodt_4` (Zenodo
  10.5281/zenodo.24310475, CC-BY-4.0), rescaled and cropped to 24 × 192 × 304.
- On the test stack: identical to stardist `predict_instances` (36 somata). F1@0.5 against the
  ground truth 0.53 (original pipeline: 0.54 on the same region; repo: 0.564 on the test set).
- The XSoma3D article is not published yet. Update `cite` once it is (see open items).
- Build scripts and review notes: `build/` on the Hub repo's `main`.
- Uploaded with `upload_folder` + `create_tag`; model card generated with
  `push_to_hub(..., prep_only_no_upload=True)` and patched as for `cochlea-ihc-unet2d`.

## Tests

| Date (UTC) | Version | Setup | Result |
| --- | --- | --- | --- |
| 2026-12-01 | `1.0` | local package, released core 0.11.0 and dev2 core 0.12.0 | passed, both weight formats (ONNX with `--devices CPUExecutionProvider`) |
| 2026-12-01 | `1.0` | Hub tag URL, released core 0.11.0 and dev2 core 0.12.0 | passed, both weight formats (same) |
| 2026-12-01 | `1.0` | pinned copy in this repo, released core 0.11.0 | passed (`onnx` on CPU, IO and hash checks) |
| 2026-12-12 | `1.0`, `main` | `gradio-space` CI ([run](https://github.com/bioimage-io/curated/actions/runs/48988107266)), Space commit `c45663a2`, core 0.12.1 / spec 0.5.17.0 | test_model passed, predict passed |
