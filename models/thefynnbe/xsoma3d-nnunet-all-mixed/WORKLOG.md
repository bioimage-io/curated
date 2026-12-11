# Work log: `thefynnbe/xsoma3d-nnunet-all-mixed`

bioimage.io package of the XSoma3D nnU-Net v2 model `Dataset105_XD_AllSpecies_Mixed` (fold 0,
`checkpoint_best.pth`) of <https://huggingface.co/Podtyazhki1337/3d-neurons-segmentation>
(commit `16b28bf6`, MIT) by Maiurov et al.: one model for rat, mouse and human brain slices, DGC
and oblique illumination. AI-generated package. Hub repo:
<https://huggingface.co/thefynnbe/xsoma3d-nnunet-all-mixed>.

## `main` updates

The `main` copy references files at the full commit that `main` pointed to at the time of the
update. It does not follow `main`.

| Date (UTC) | Pinned commit | Same package as | Note |
| --- | --- | --- | --- |
| 2026-12-07 | [`caec8a2e`](https://huggingface.co/thefynnbe/xsoma3d-nnunet-all-mixed/commit/caec8a2e567cd0b489c63506134525e3b6953ebd) | `1.0` | first upload |

2026-12-07: `build/` (AI-generated build and check scripts, review notes, check results and
`OTHER-MODELS.md` with the skipped XSoma3D models) added to `main` in commit
[`34395f8a`](https://huggingface.co/thefynnbe/xsoma3d-nnunet-all-mixed/commit/34395f8a3f7f1acad26a81a1b7101dc29ef3d313). The package files are unchanged, so
the `main` copy was not re-pinned.

## Versions

### `1.0` (2026-12-07, Hub commit `caec8a2e`)

- **Model format 0.5.16** (development version of `bioimageio.spec`, not released at upload
  time), because the instance post-processing needs the `blockwise: false` flag of `custom`
  processing. Released tools (core 0.12.0, spec 0.5.15.0) can't load it yet. Re-test with the
  released tools once they implement format 0.5.16 (open item). Done 2026-12-10: passes with the released core
  0.12.1 / spec 0.5.17.0 (see "Tests").
- Weights:
  - `pytorch_state_dict`: the `network_weights` of the original checkpoint (values unchanged);
    architecture `xsoma3d_nnunet.py`, a subclass of `dynamic_network_architectures`'
    `PlainConvUNet` (nnU-Net's network library, Apache-2.0; dependency approved by the
    maintainer on 2026-12-07) with the `plans.json` settings, nnU-Net's 8-fold mirroring TTA and
    the softmax
  - `torchscript` and `onnx` (include the TTA, no `dynamic_network_architectures` needed),
    derived; both kept on request (package ≈ 555 MB)
- Preprocessing `zero_mean_unit_variance` (nnU-Net's z-score; the planned spacing is (1, 1, 1),
  so nnU-Net doesn't resample).
- Outputs: `probability` and `labels` (`custom` step `xsoma3d_instances.py`, numpy/scipy port of
  the original `probability_to_instances`: threshold 0.6, 26-connectivity, remove < 20000 voxels
  or < 4 planes; identical to the original on the test data), with `blockwise: false`.
- Input min 32 × 256 × 256 (training patch; instance normalization), step 8 / 64 / 64, halo
  8 / 64 / 64.
- Test data: crop of the XSoma3D test-split stack `mice_neurons_dodt/.../dodt_4` (CC-BY-4.0).
- Checks (details in the package documentation):
  - same crop as the original `nnUNetPredictor`: mean |Δ probability| 3.6e-5
  - tiled 56 × 512 × 512 region, development core with `blockwise: false`: the six somata of
    `labels` are identical to post-processing the stitched probability, also across blocks; one
    extra object at the region corner, because core applies post-processing before cropping
    the reflect padding of the halo (open item)
- Cite: the XSoma3D dataset and code releases (Zenodo) and nnU-Net; the article isn't published
  yet (open item). Authors: the 8 creators of the code release.
- Model card: `base_model: Podtyazhki1337/3d-neurons-segmentation` added (the Hub tags the
  relation as `quantized`), "Related" links to the original repo and to
  `thefynnbe/xsoma3d-stardist3d-mice-dgc`.
- Skipped XSoma3D models and reasons: `build/OTHER-MODELS.md` on the Hub repo.

## Tests

| Date (UTC) | Version | Setup | Result |
| --- | --- | --- | --- |
| 2026-12-07 | `1.0` | local package, dev tools (spec 0.5.16.0, core 0.12.0 + `blockwise` support) | passed, all 3 weight formats (ONNX with `--devices CPUExecutionProvider`; 1 of 2.1 M label voxels differs, within tolerance) |
| 2026-12-07 | `1.0` | Hub tag URL, dev tools (same) | passed, all 3 weight formats (same) |
| 2026-12-07 | `1.0` | pinned copy in this repo, dev spec 0.5.16.0 | valid (IO and hash checks) |
| 2026-12-10 | `1.0` | pinned copy in this repo (Hub commit `caec8a2e`), released core 0.12.1 / spec 0.5.17.0 (format updated on load to 0.5.17), dynamic_network_architectures 0.4.4, torch 2.15.0 | passed, all 3 weight formats (ONNX with `--devices CPUExecutionProvider`; 1 of 2.1 M label voxels differs, within tolerance) |
| 2026-12-10 | `1.0`, `main` | `gradio-space` (Space commit `c45663a2`, core 0.12.1 / spec 0.5.17.0) | error: the Space can't import the `pytorch_state_dict` architecture (`xsoma3d_nnunet.py` needs `dynamic_network_architectures`, not installed on the Space); `test_model` returned no validation summary |
| 2026-12-10 | `1.0` | `gradio-local-dev2` (core `dev` with the `test()`/`test_model` fixes, `400e151c`; spec 0.5.17.0; no `dynamic_network_architectures`) | `test_model`: `torchscript` and `onnx` pass all tests, `pytorch_state_dict` fails on the import (status `valid-format`); `predict`: error, the server loads the default `pytorch_state_dict` adapter and doesn't fall back |
