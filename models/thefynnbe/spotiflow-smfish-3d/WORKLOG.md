# Work log: `thefynnbe/spotiflow-smfish-3d`

bioimage.io package of the Spotiflow `smfish_3d` (3D) pretrained Spotiflow model by Albert Dominguez Mantes and
Martin Weigert (weigertlab). AI-generated package. Hub repo:
<https://huggingface.co/thefynnbe/spotiflow-smfish-3d>.

## `main` updates

The `main` copy references files at the full commit that `main` pointed to at the time of the
update. It does not follow `main`.

| Date (UTC) | Pinned commit | Same package as | Note |
| --- | --- | --- | --- |
| 2026-12-01 | [`607cefa3`](https://huggingface.co/thefynnbe/spotiflow-smfish-3d/commit/607cefa3dce2eb8dffebb00155f5ac98142e4490) | `1.0` | first upload |

2026-12-01: `build/` (AI-generated build scripts and review notes) added to `main` in commit
[`f2f2d2cc`](https://huggingface.co/thefynnbe/spotiflow-smfish-3d/commit/f2f2d2cc20f3367808fe24b3f301b6d76bae4661). The package files are unchanged, so
the `main` copy was not re-pinned. The shared scripts are in `build/common/` of `thefynnbe/spotiflow-general`.

2026-12-04: model card (`README.md`) gets `base_model_relation: finetune` in commit
[`17558f61`](https://huggingface.co/thefynnbe/spotiflow-smfish-3d/commit/17558f619a1223719cec1fd568949d323742a0ab). The `base_model`
(`thefynnbe/spotiflow-synth-3d`, from `parent`) was there, but the Hub had inferred
`quantized`. README-only, not re-pinned.

## Versions

### `1.0` (2026-12-01, Hub commit `607cefa3`)

- Model format 0.5.12.
- Original weights: `smfish_3d` of weigertlab/spotiflow-models release 0.6.0 (BSD-3-Clause),
  the only 3D model trained on real data (Platynereis smFISH). Model-level
  `parent: huggingface/thefynnbe/spotiflow-synth-3d` `1.0`: fine-tuned from `synth_3d` per the
  Spotiflow docs (its training config says otherwise; weights are only 7% apart).
- Same structure, sizes and halo note as `spotiflow-synth-3d` (threshold 0.4).
- Test data: a real crop (channel 1 = smFISH, z 177–209, y 672–800, x 512–640) of the authors'
  Platynereis volume on Zenodo 14914082 (BSD-3), read by HTTP range requests; 156 spots,
  identical to `Spotiflow.predict`.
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
