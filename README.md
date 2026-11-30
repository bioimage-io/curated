# bioimage.io descriptions

Curated [bioimage.io](https://bioimage.io) resource descriptions (`bioimageio.yaml`) for
pretrained models hosted on the Hugging Face Hub, plus an index of them.

This repository is the Hugging Face dataset
[`bioimage-io/descriptions`](https://huggingface.co/datasets/bioimage-io/descriptions).

## Layout

```
index.json                                   # index of all described resources
models/<hf_user_or_org>/<hf_repo>/<version>/bioimageio.yaml
models/<hf_user_or_org>/<hf_repo>/<version>/<additional files, only if unavoidable>
models/<hf_user_or_org>/<hf_repo>/WORKLOG.md   # per-model history, `main` updates, tests
```

- `<version>` is the git revision (branch or tag) of the Hugging Face model repo that
  the description refers to, e.g. `main` or `1.3`.
- Every file reference in a `bioimageio.yaml` is an absolute URL. Nothing is resolved
  relative to this repository.
- Branch copies (`main`) reference Hub files by the **full commit hash** that the branch
  pointed to at the last update (`resolve/<40-char sha>/…`), never by `resolve/main/…`,
  so pushes to the Hub repo can't break them. Re-pin deliberately: update the URLs, the
  `sha256` and `created_at` (date of the pinned commit) in `index.json`, and add a row to
  the "`main` updates" table in the model's `WORKLOG.md`.

### `index.json`

```jsonc
{
  "count_per_type": {"dataset": 0, "model": <n>, "notebook": 0},  // keep in sync with items
  "items": [
    {
      "id": "huggingface/<hf_user_or_org>/<hf_repo>",
      "type": "model",
      "versions": [
        {
          "created_at": "<ISO 8601 UTC>",   // date of the HF revision's commit
          "sha256": "<sha256 of the bioimageio.yaml in this repo>",
          "source": "https://huggingface.co/datasets/bioimage-io/descriptions/resolve/main/models/<user>/<repo>/<version>/bioimageio.yaml?download=true",
          "version": "<version>"
        }
      ]
    }
  ]
}
```

Recompute `sha256` whenever a `bioimageio.yaml` changes (`shasum -a 256 <file>`).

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

As of 2026-11-30 this is `bioimageio.core 0.11.0` → `bioimageio.spec==0.5.12.0`, so the
model format to use is `format_version: 0.5.12`. Validate and test with exactly those
released versions, not with local development installs.

> **While the `bioimageio.spec` update is underway (decided 2026-11-30):** write
> descriptions in the released format (0.5.12). Test them with the released tools *and*
> with the local development installs (`bioimageio.spec` 0.5.15 from the
> `spec-bioimage-io` repo, `bioimageio.core` 0.12.0 from `core-bioimage-io-python`,
> conda env `dev2`). Once the update is released, return to the plain rule above.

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
- [ ] The released `bioimageio.spec` 0.5.12.0 is incompatible with pydantic 2.14. Pin
      `pydantic<2.14` in a patch release, or document it.
- [ ] Update the remaining descriptions (format 0.5.7) to the current released format
      version.
- [ ] Commit the `bioimageio.spec` resolver fix and open a PR.
- [ ] Decide whether the `1.2` tag of `thefynnbe/ambitious-sloth` should be indexed.
- [ ] Decide whether to delete the `1.0` tag of `thefynnbe/stardist-2d-versatile-fluo`
      on the Hub (it is no longer indexed here).
- [x] Pin the `main` copies to commit hashes.
- [ ] Decide whether to pin tag copies (`1.3`, `2.0`, …) to commit hashes too.
- [ ] Decide whether `index.json` should record the pinned commit (and an `updated`
      timestamp) per version, in addition to the per-model work logs.
- [ ] Remote `predict` via `bioimage-io/bioimage-io-gradio-server` fails from dev2: client
      core 0.12.0 and server core 0.11.0 serialize sample blocks differently. Either
      redeploy the server with matching core or keep 0.12 backward compatible, then rerun.
- [ ] Choose a structure for recording test results in this repo.
