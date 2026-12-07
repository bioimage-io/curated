# Curated resource descriptions for bioimage.io

[bioimage.io](https://bioimage.io) resource descriptions (`bioimageio.yaml`) for pretrained
models hosted on the Hugging Face Hub (later possibly other resource types), curated by the
bioimage.io team, plus an index of them.

This repository is the Hugging Face dataset
[`bioimage-io/curated`](https://huggingface.co/datasets/bioimage-io/curated).

## Layout

```
index.json                                   # index of all described resources
models/<hf_user_or_org>/<hf_repo>/<version>/bioimageio.yaml
models/<hf_user_or_org>/<hf_repo>/<version>/<additional files, only if unavoidable>
models/<hf_user_or_org>/<hf_repo>/<version>/tests/<backend>.json   # latest test result per backend
models/<hf_user_or_org>/<hf_repo>/WORKLOG.md   # per-model history, `main` updates, tests
scripts/remote_test.py                         # writes the tests/<backend>.json files
```

- `<version>` is the git revision (branch or tag) of the Hugging Face model repo that
  the description refers to, e.g. `main` or `1.3`.
- Every file reference in a `bioimageio.yaml` is an absolute URL. Nothing is resolved
  relative to this repository.
- Hub files are referenced by the **full commit hash** that the version's branch or tag
  points to (`resolve/<40-char sha>/…`), never by the branch or tag name. This applies to
  `main` and to version tags alike, so pushes to the Hub repo and moved tags can't
  break a description. For tags, use the commit
  (`HfApi().model_info(<repo>, revision=<tag>).sha`), not the tag object ID.
- Re-pin a branch copy (`main`) deliberately:
  - update its URLs
  - update its `sha256`, `created_at` (date of the pinned commit) and `updated` in
    `index.json`
  - add a row to the "`main` updates" table in the model's `WORKLOG.md`

  Only re-pin when files under `package/` changed, not for README-only commits.

### `index.json`

```jsonc
{
  "count_per_type": {"dataset": 0, "model": <n>, "notebook": 0},  // keep in sync with items
  "items": [
    {
      "id": "huggingface/bioimage-io/curated/models/<hf_user_or_org>/<hf_repo>",
      "type": "model",
      "versions": [
        {
          "created_at": "<ISO 8601 UTC>",   // date of the pinned HF commit
          "sha256": "<sha256 of the bioimageio.yaml in this repo>",
          "source": "https://huggingface.co/datasets/bioimage-io/curated/resolve/main/models/<user>/<repo>/<version>/bioimageio.yaml?download=true",
          "updated": "<ISO 8601 UTC>",      // last change of that bioimageio.yaml in this repo
          "version": "<version>"
        }
      ]
    }
  ]
}
```

The `id` points to the description folder in this dataset
(`huggingface/bioimage-io/curated/models/<user>/<repo>`), not to the Hub model repo
(`huggingface/<user>/<repo>`). Loaded with `bioimageio.spec`, the short form would resolve to
the original `package/bioimageio.yaml` in the model repo instead of the curated copy here.
`parent` and similar references inside a `bioimageio.yaml` still use the model repo form.

Whenever a `bioimageio.yaml` changes, recompute its `sha256` (`shasum -a 256 <file>`) and
set `updated`. `source` always points to the description in this repo; the Hub commit it
pins is only in the yaml's URLs.

### Test results

`models/<user>/<repo>/<version>/tests/<backend>.json` holds the latest result of
`scripts/remote_test.py` for one test setup, e.g. `gradio-space` (the
`bioimage-io/bioimage-io-gradio-server` Space) or `gradio-local-dev2` (a local server
started from conda env `dev2`). Each run overwrites the file, and git keeps the history. A
result contains:

- `tested_at`, `backend`, `server`
- `description_sha256`: the result is stale once it differs from the `sha256` in
  `index.json`
- `client_env`, and `server_env` (from the server's validation summary)
- `test_model`: status and the full validation summary of the server-side
  `bioimageio test`
- `predict`: remote prediction on the test inputs without input padding, compared with
  the test outputs per output tensor

Add a one-line summary of each run to the "Tests" table in the model's `WORKLOG.md`.

## Guidelines for finding and adding models

### 1. Relevance

Only add models that are relevant to the bioimage analysis community: models that
process microscopy or other biological and biomedical images (segmentation,
detection, restoration, reconstruction, classification, …). General-purpose vision or
language models do not belong here, even if they are tagged `biology`.

### 2. No (near) duplicates

Avoid "model spam". Before adding a model, check:

- **bioimage.io itself**: is the same network (same weights or same training) already
  in the bioimage.io collection, e.g. as a Zenodo record?
- **this index**: is it already listed under another Hugging Face repo?
- **variants on the Hub**: many Hub repos are re-uploads, format conversions or
  quantized variants of the same weights. For example, a search for `cellpose` returns
  many `cellpose-sam` quantization variants.

A format conversion of existing weights belongs in the existing description as an
additional `weights` entry (with `parent`), not in a new model. Add a near-duplicate
only if it is clearly better, e.g. variable input size instead of a fixed size, or
included post-processing. Then say what it adds over the existing version in the
description and documentation.

### 3. Spec format version

Use the latest model format version implemented by the `bioimageio.spec` version that
the **latest released `bioimageio.core`** pins. Development installs may already
implement newer formats that no released tool can load.

```bash
curl -s https://pypi.org/pypi/bioimageio.core/json | python3 -c \
  "import json,sys; i=json.load(sys.stdin)['info']; print(i['version'], [r for r in i['requires_dist'] if 'spec' in r])"
```

As of 2026-12-07 this is `bioimageio.core 0.12.0` → `bioimageio.spec==0.5.15.0`, so the
model format to use is `format_version: 0.5.15` (decided 2026-12-07; packages published
before in 0.5.12 stay as they are). Validate and test with exactly those released versions,
not with local development installs.

> **Exception:** a package that needs a feature only the development versions implement
> (e.g. the `blockwise` flag of `custom` processing, format 0.5.16) uses that format and is
> tested with the development installs (conda env `dev2`: `bioimageio.spec` from
> `spec-bioimage-io`, `bioimageio.core` from `core-bioimage-io-python`). Say so in its work log
> and re-test it with the released tools once they implement the format.

### 4. Variable input sizes

Prefer variable inputs wherever the network allows it:

- Describe spatial input axes with a parameterized size (`size: {min: …, step: …}`) and
  output axes with a size reference to the input
  (`size: {tensor_id: …, axis_id: …}`), plus a `halo` where tiling needs one.
- Find `min` and `step` empirically. Run the weights on a range of sizes; U-Nets
  typically need multiples of 2^depth (times any grid factor).
- Exported weights (ONNX in particular) may have fixed shapes baked into the graph,
  even if the original network is fully convolutional. Look for fixed declared
  dimensions *and* hard-coded constants (e.g. in `Reshape`/`Resize`). If the
  original weights are available, re-export with dynamic dimensions rather than
  describing a fixed size (see the StarDist example below).

### 5. Normalization

The preprocessing must include an input normalization that matches how the model was
trained, e.g. `scale_range` (percentile-based) or `zero_mean_unit_variance`. Take it
from the original training code or package, don't guess. Omit normalization only for
a very good, documented reason (e.g. the normalization is part of the network graph).

### 6. Prefer complete models

Prefer descriptions that take the user all the way to a usable result:

- StarDist models should include the `stardist_postprocessing` step (available since
  model format 0.5.10) with the original thresholds, `n_rays`, `grid` and border
  settings, so the output is an instance label image, not raw probabilities and
  distances.
- Likewise use other model-specific post-processing steps the spec offers (e.g.
  Cellpose flow dynamics) where applicable.
- Include test tensors, sample tensors (both are needed for FAIR compliance), a cover
  image and documentation.

### 7. Provenance and AI transparency

Every description must make clear where everything comes from and who (or what) made
it.

- **Credit the original authors.** Put them in `authors` and cite their publications
  *and* the original release (e.g. the Zenodo DOI) in `cite`. Never invent metadata
  such as ORCIDs, affiliations or emails.
- **Record derivation.** Give derived weights a `parent` pointing to the original
  weights entry, which must itself be included. Give every weights entry `authors`:
  the original authors for original weights, the converter for derived weights.
  Describe the conversion in `comment` and in the documentation (tool versions and
  the exact command).
- **Link sources.** Add the original release to `links`, and reference original files
  by URL instead of copying them.
- **Mark AI-generated work.** If an AI assistant created or substantially adapted a
  package or description:
  - start the `description` with `[AI-generated package]` (or similar)
  - add the `ai-generated` tag
  - list the assistant (model name and vendor) in `packaged_by`, together with the
    responsible human
  - list the assistant in the `authors` of any weights it produced
  - state it at the top of the documentation

  Never claim a human review that did not happen.
- **Pin integrity.** Every file reference needs a `sha256`. Check hashes against the
  source (Hub LFS object IDs are sha256; Zenodo lists md5 only, so download and hash).

### 8. Licenses

Creating metadata or adding files must not violate any license.

- Check the license of the weights, the training data, and every file you reference
  or copy (cover images, sample data, documentation).
- Keep the original `license` (SPDX id). Never relicense, and keep attribution
  requirements (e.g. BSD and MIT notices, CC-BY attribution) through `authors`,
  `cite` and the documentation.
- Prefer *referencing* original files by URL over copying them. Copy or re-host files
  only if their license allows redistribution.
- Generated files (e.g. test tensors computed from sample data) are derived from that
  data and fall under its license.
- If a model's license is missing, unclear, or forbids redistribution or derivative
  works, don't add the model. Ask the authors instead.

## Practical notes

- **Hugging Face URLs:** use `https://huggingface.co/<repo>/resolve/<revision>/<path>`
  (optionally with `?download=true`), never `/blob/`, which returns an HTML page.
  Pin a version by using its tag as `<revision>`.
- **Zenodo URLs:** use `https://zenodo.org/records/<id>/files/<name>`. The
  `/api/records/<id>/files/<name>/content` form has no file extension, so bioimageio
  cannot detect the file type and validation fails.
- **Testing:** run `bioimageio test <yaml>` (or `bioimageio.core.test_model`) for
  every weight format. On macOS, onnxruntime may use the CoreML execution provider,
  which computes at reduced precision and can fail reproducibility checks. Compare
  against the CPU provider before concluding that test tensors are wrong.
- **Description and documentation:** keep `description` to at most 512 characters (the
  validator warns otherwise) and put the details in the documentation. The
  documentation should have a `# Validation` section saying how the model was tested;
  the validator warns if it is missing.
- **Test after publishing:** after uploading to the Hub, run `bioimageio test` on the
  package loaded from the Hub (by its tag URL), not only on the local copy. This catches
  broken URLs, missing files and wrong tags.
- **Version dates:** for `created_at`, use the commit a tag points to. A tag created with
  a message (e.g. from `version_comment`) has its own ID in `HfApi().list_repo_refs`,
  which differs from the commit ID. Get the commit with
  `HfApi().model_info(<repo>, revision=<tag>).sha` and its date from
  `HfApi().list_repo_commits(<repo>)`.
- **Test tensors:** take them from the original release whenever they fit the
  description. Generate new ones only if unavoidable (e.g. for a fixed input shape),
  and document how they were made.
- **Large files** (`*.npy`, `*.onnx`, `*.tiff`) are stored with Git LFS (see
  `.gitattributes`). Avoid adding files to this repo at all where a URL reference
  works.
- **Publishing a new model package to the Hub:** `bioimageio.spec._hf.push_to_hub`
  writes a model card, uploads `package/` and creates a version tag. To keep remote
  files as references (a "light" package), package with `local_files_only=True`.
  `push_to_hub` doesn't expose that option yet.

- **Candidates and publishing:** prepare new or derived packages in the gitignored
  `candidates/<name>/` folder (`package/`, `scripts/`, `NOTES.md`) and upload only after a
  human review. To publish: generate the model card with
  `push_to_hub(descr, "thefynnbe", prep_dir=..., prep_only_no_upload=True)`, patch it
  (spec/core versions, missing `![`, "Related" link), put the original `bioimageio.yaml` back
  into `package/`, then run `scripts/publish_hf.py <prep dir> <repo> <version> [private]`.
  Test from the Hub tag URL, write the pinned copies with
  `scripts/pin_yaml.py <package dir> <repo> <commit> models/<user>/<repo>/<version>/bioimageio.yaml`,
  and index them. Clean up: check the local files with `scripts/verify_uploaded.py`, delete
  them, and upload the build scripts and review notes to `build/` on the repo's `main`.

## Building on a model found on the Hub

When a new upload builds on an existing Hugging Face model repo, first decide whether a
new repo is needed at all.

### Open a pull request when the changes don't fully supersede it

If the changes improve the existing repo, a pull request on that repo can be better
than publishing a new one. Examples: fixing a `bioimageio.yaml`, adding test tensors,
missing metadata, normalization, or an additional weights format. A pull request avoids
a near duplicate (guideline 2) and leaves the owner in control.

- **Only recommend a pull request if the original repo already has a
  `bioimageio.yaml` or clearly describes a bioimage.io model.** Don't push bioimage.io
  packaging onto developers who haven't chosen it.
- **Every pull request needs explicit authorization from a human, for that specific
  pull request.** This avoids spamming model developers. An AI assistant may prepare
  and propose a pull request, but must not open one on its own initiative.
- `HfApi().upload_folder(..., create_pr=True)`, or
  `push_to_hub(descr, "<owner>", create_pr=True)` if `descr.id` equals the existing repo
  name.
- Say in the pull request description what changes and why, where any new files come
  from, and that the contribution is AI-generated, if it is (guideline 7).
- Index the original repo only once the pull request is merged.

Publish a new repo if the new version entirely supersedes the found one, or if a pull
request isn't appropriate (see above). The fixed input size of
`yzx9/stardist-2d-versatile-fluo-onnx` was both: a re-export was needed to fix it, and
the repo has no `bioimageio.yaml`.

### Reference the found repo in the new upload

If you publish a new repo, reference the found repo so the connection stays visible:

- **The new weights derive from the found repo's weights** (converted, fine-tuned,
  quantized): set the model-level `parent` to it.

  ```yaml
  parent:
    id: huggingface/<user_or_org>/<repo>
    version: '1.3'   # optional: a version tag of that repo (not 'main')
  ```

  The model card generated by `push_to_hub` turns this into `base_model` metadata and a
  "Finetuned from model" line, which links the two repos on the Hub. Also give each
  derived weights entry a weights-level `parent`, pointing to the weights entry it was
  converted from, and include that original entry (guideline 7).

  **The model card always needs `base_model`** when the weights derive from a Hub repo,
  including when the description has no model-level `parent` (e.g. because the found
  repo has no `bioimageio.yaml`). Then add `base_model: <user_or_org>/<repo>` to the
  card's YAML front matter yourself. The Hub infers the relation and adds the tag
  `base_model:<relation>:<repo>` (`HfApi().model_info(...).tags`). It labels our format
  conversions `quantized`, its usual label for conversions. Leave `base_model_relation`
  unset for wrappers and conversions: the Hub accepts only `adapter`, `merge`,
  `quantized` and `finetune` (it rejects e.g. `wrapper`), and `adapter` would mean the
  repo holds only add-on weights that need the base model. For a real fine-tune, set
  `base_model_relation: finetune` explicitly. See
  <https://huggingface.co/docs/hub/model-cards#specifying-a-base-model>.
- **The new upload only builds on the found repo's work** (e.g. re-exported from the
  same original release): don't use `parent`, because that would claim the weights
  derive from the found repo. Instead add the repo URL to `links` and explain the
  relation in the documentation, e.g. "Supersedes `https://huggingface.co/<user>/<repo>`:
  same original weights, re-exported with dynamic input size."
- In both cases, also link the found repo on the new repo's landing page (the root
  `README.md` model card, e.g. a "Related" entry under "Model Sources"). This changes
  only the landing page, not the bioimage.io package, so it needs no new model version.
  Upload just `README.md` to `main` (`HfApi().upload_file(...)`) and leave `package/` and
  the version tags untouched.

## Private repositories (not indexed)

Packages uploaded as private Hugging Face repos to revisit later. They are not in
`index.json` and have no copy under `models/`.

| Repo | Version | Why private | Notes |
| --- | --- | --- | --- |
| `thefynnbe/condensatenet-v1` | `1.0` (commit `3a6b12da`) | open questions with the original authors | AI-generated package of `rajlab/condensatenet-v1` (MIT). `rajlab/condensatepose-model` holds untrained weights, so v1 was packaged instead. Open: normalization (training 0.1/99.9 vs. inference 0.5/99.5 percentiles), their inference code uses untrained upsampling blocks, license mismatch (Apache-2.0 file vs. MIT elsewhere), Cellpose flow dynamics only approximates their post-processing. Build scripts and review notes: `build/` on the repo's `main`. Model card has `base_model: rajlab/condensatenet-v1` (2026-12-04). |

## Work log

See [WORKLOG.md](WORKLOG.md).

## Open items

- [x] Replace `models/yzx9/stardist-2d-versatile-fluo-onnx` (and its generated test
      tensors) with `models/thefynnbe/stardist-2d-versatile-fluo/<version>` and update
      `index.json`.
- [x] Publish a new version of `thefynnbe/stardist-2d-versatile-fluo` with
      `stardist_postprocessing` (done: `2.0`, model format 0.5.12).
- [ ] Fix the missing `![` for output sample images in the `bioimageio.spec` model card
      template (`_hf_card.py:280`).
- [ ] `push_to_hub`: add options to keep the description's format version and to
      create a light package (`local_files_only=True`).
- [ ] `push_to_hub`: allow setting `base_model` (and `base_model_relation`) without a
      model-level `parent`, e.g. for a found repo that has no `bioimageio.yaml`.
- [ ] The released `bioimageio.spec` 0.5.12.0 is incompatible with pydantic 2.14. Pin
      `pydantic<2.14` in a patch release, or document it.
- [ ] Update the remaining descriptions (format 0.5.7) to the current released format
      version.
- [x] Commit the `bioimageio.spec` resolver fix (on `dev`, `cdd0f4ac`, pushed).
- [ ] Decide whether the `1.2` tag of `thefynnbe/ambitious-sloth` should be indexed.
- [ ] Decide whether to delete the `1.0` tag of `thefynnbe/stardist-2d-versatile-fluo`
      on the Hub (it is no longer indexed here).
- [x] Pin the `main` copies to commit hashes.
- [x] Pin tag copies (`1.3`, `1.1`, `2.0`) to commit hashes too.
- [x] Add an `updated` timestamp per version to `index.json` (no commit field: `source`
      points to the description in this repo).
- [x] Deploy the updated `bioimage-io-gradio-server` and rerun the tests against the
      Space (Space commit `fde9c633`, core 0.12.0 / spec 0.5.15.0; all versions pass).
- [ ] `GradioModelAdapter.test()` (bioimageio.core) swallows the server error when the
      first attempt fails and returns `None`, so `test_model` errors have no details.
- [ ] `bioimageio.core`: with default halo padding, `scale_range` percentiles are computed
      on the reflect-padded input, so `predict_*` results differ from the test outputs
      (StarDist: 21% of label pixels). Decide whether statistics should be computed on the
      unpadded input.
- [x] Add `base_model` to the model cards of all wrappers whose weights derive from a Hub
      repo (2026-12-04).
- [x] Choose a structure for recording test results in this repo
      (`<version>/tests/<backend>.json`, see "Test results").
- [x] Review the Hub candidate shortlist (work log, 2026-11-30) and pick models to add
      (picked: cochlea U-Net, Xenopus StarDist3D, XSoma3D StarDist3D, original Spotiflow,
      CondensatePose).
- [x] Review the five local candidate packages in `candidates/` and decide how to proceed
      (2026-12-01): cochlea and XSoma3D StarDist published and indexed; CondensateNet v1
      uploaded as a private repo (see "Private repositories").
- [x] `xenopus-stardist3d-nuclei`: published and indexed (2026-12-01); Mari Tolonen credited
      via `cite` only.
- [x] Spotiflow: published and indexed `general`, `synth_3d` and `smfish_3d` (2026-12-01);
      `hybiss` and `synth_complex` skipped, `fluo_live` dropped after the benchmark.
- [x] XSoma3D: other benchmark models reviewed (2026-12-07); nnU-Net v2 all-species model
      published as `thefynnbe/xsoma3d-nnunet-all-mixed`, the rest skipped (see its `build/`).
- [ ] XSoma3D: update the `cite` of `thefynnbe/xsoma3d-stardist3d-mice-dgc` and
      `thefynnbe/xsoma3d-nnunet-all-mixed` once the article is published.
- [ ] `thefynnbe/xsoma3d-nnunet-all-mixed` uses model format 0.5.16 (unreleased; needed for the
      `blockwise` flag of `custom` processing). Re-test it with the released tools once they
      implement 0.5.16, and commit/release the core support (staged in `core-bioimage-io-python`
      on 2026-12-07).
- [ ] `bioimageio.core`: in padded/tiled prediction, post-processing runs before the input padding
      (halo) is cropped, so samplewise steps see reflect-padded content at the sample border (e.g.
      an extra soma at the border of a tiled XSoma3D nnU-Net prediction). Crop before samplewise
      post-processing?
- [ ] `bioimageio.core` `StardistPostprocessing3D` asserts `labels.dtype == np.int32`, which
      fails with an empty `AssertionError` when NMS finds no object. Cast instead of asserting.
- [x] `bioimageio.spec` `resolve_huggingface_source`: resolve the index ids
      `huggingface/bioimage-io/curated/models/<user>/<repo>[/<version>]` to the copies in
      this dataset (local `spec-bioimage-io`, `dev`, uncommitted; 2026-12-07).
- [ ] Commit and release the `bioimageio.spec` resolver change for index ids.
- [ ] `bioimageio.core` ONNX backend passes all available providers to onnxruntime, so on
      macOS CoreML (reduced precision) is used by default and reproducibility tests fail.
      Consider preferring `CPUExecutionProvider` for tests.
