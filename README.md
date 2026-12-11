---
pretty_name: Curated bioimage.io resource descriptions
tags:
  - bioimage.io
  - bioimage-analysis
  - microscopy
  - biology
  - model-zoo
size_categories:
  - n<1K
configs:
  - config_name: main
    default: true
    data_files:
      - split: models
        path: models_main.jsonl
  - config_name: versioned
    data_files:
      - split: models
        path: models_versioned.jsonl
---

# Curated resource descriptions for bioimage.io

[bioimage.io](https://bioimage.io) resource descriptions (`bioimageio.yaml`) for pretrained
models hosted on the Hugging Face Hub (later possibly other resource types), curated by the
bioimage.io team, plus an index of them.

The dataset viewer shows one row per indexed model version, with its timestamps and its
latest test result on the bioimage.io Gradio Space (see "Test results"). Subsets: `main` (the
`main` branch copies, `models_main.jsonl`) and `versioned` (the version tags,
`models_versioned.jsonl`).
The descriptions themselves are the `bioimageio.yaml` files under `models/`.
Each description keeps the license of the model it describes (its `license` field).

Load a description with [`bioimageio.spec`](https://github.com/bioimage-io/spec-bioimage-io)
or [`bioimageio.core`](https://github.com/bioimage-io/core-bioimage-io-python) via its
`source` URL from the index:

```python
from bioimageio.spec import load_description

descr = load_description(
    "https://huggingface.co/datasets/bioimage-io/curated/resolve/main/"
    "models/thefynnbe/stardist-2d-versatile-fluo/2.0/bioimageio.yaml"
)
```

This repository is the Hugging Face dataset
[`bioimage-io/curated`](https://huggingface.co/datasets/bioimage-io/curated). It is developed
on GitHub at [`bioimage-io/curated`](https://github.com/bioimage-io/curated), where CI tests
the descriptions and syncs them to the Hub (see "CI and sync").

## Layout

```
index.json                                   # index of all described resources
models_main.jsonl                            # viewer table: one row per indexed `main` version (generated)
models_versioned.jsonl                       # viewer table: one row per indexed version tag (generated)
models/<hf_user_or_org>/<hf_repo>/<version>/bioimageio.yaml
models/<hf_user_or_org>/<hf_repo>/<version>/<additional files, only if unavoidable>
models/<hf_user_or_org>/<hf_repo>/<version>/tests/<backend>.json   # latest test result per backend
models/<hf_user_or_org>/<hf_repo>/WORKLOG.md   # per-model history, `main` updates, tests
scripts/remote_test.py                         # writes the tests/<backend>.json files
scripts/models_table.py                        # writes the models_*.jsonl tables
scripts/ci.py                                  # helpers for the GitHub workflows
.github/workflows/test.yml                     # tests on the Gradio Space (see "CI and sync")
.github/workflows/sync.yml                     # syncs GitHub and the Hugging Face dataset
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
  - rerun `python scripts/models_table.py`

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
set `updated`. After any change to `index.json`, rerun `python scripts/models_table.py`
to update the viewer tables `models_*.jsonl`. `source` always points to the description in this repo; the Hub commit it
pins is only in the yaml's URLs.

### Test results

`models/<user>/<repo>/<version>/tests/<backend>.json` holds the latest result of
`scripts/remote_test.py` for one test setup, e.g. `gradio-space` (the
`bioimage-io/bioimage-io-gradio-server` Space) or `gradio-local-dev2` (a local server
started from conda env `dev2`). Each run overwrites the file, and git keeps the history. A
result contains:

- `tested_at`, `backend`, `server`
- `server_commit`: for a Hugging Face Space, the commit the Space runs (empty for a server
  URL)
- `description_sha256`: the result is stale once it differs from the `sha256` in
  `index.json`
- `client_env`, and `server_env` (from the server's validation summary)
- `test_model`: status and the full validation summary of the server-side
  `bioimageio test`
- `predict`: remote prediction on the test inputs without input padding, compared with
  the test outputs per output tensor

Add a one-line summary of each manual run to the "Tests" table in the model's `WORKLOG.md`.
CI adds a row only when a version's status changes (`scripts/ci.py report`); git keeps the
history of the other CI runs.

The tables the dataset viewer shows, `models_main.jsonl` and `models_versioned.jsonl`, have
one row per `main` or tagged version in `index.json`:
`id` (without the `huggingface/bioimage-io/curated/models/` prefix), `version`,
`created_at`, `updated`, and from the `gradio-space` result (empty if there is none):
`tested_at`, the `test_model` and `predict` status, `stale`, `format_version`, the Space commit
(`server_commit`), the server's `bioimageio.core` and `bioimageio.spec` versions
(`server_core`, `server_spec`), the first
`error`, and a `result` URL to the full result file. `remote_test.py` rewrites them after each
run. They are derived from `index.json`, so rerun `python scripts/models_table.py` (standard
library only) after every change to `index.json`. The full results don't fit one table
schema (their nested validation summaries differ between files, e.g. dict keys that are
file URLs), so the viewer shows only these columns.

## CI and sync

The repository is developed on GitHub,
[`bioimage-io/curated`](https://github.com/bioimage-io/curated), and synced to the Hugging
Face dataset. Push to GitHub. Don't push to or edit the dataset on the Hub: the next sync
overwrites it.

- **Sync** (`.github/workflows/sync.yml`; on every push to `main`, after each commit of test
  results, and daily): uploads `main` to the dataset with
  [`huggingface/hub-sync`](https://github.com/huggingface/hub-sync), as one commit per sync
  with changes ("Sync from bioimage-io/curated via hub-sync"), so the dataset's git history
  differs from GitHub's. Hub files that aren't on GitHub are deleted (except
  `.gitattributes`). `.github/` and the root `.git*` files aren't uploaded. Needs the
  repository secret `HF_TOKEN`, a Hugging Face token with write access to the dataset.
- **Tests on the Gradio Space** (`.github/workflows/test.yml`; every 12 hours, on pushes that
  change `index.json` or a `bioimageio.yaml`, and manually): runs `scripts/remote_test.py` for
  each indexed version whose `gradio-space` result is out of date:
  - there is no result yet
  - it is stale (the description changed)
  - it comes from another commit of the Space (`server_commit`), so each Space update is
    tested within 12 hours
  - it is older than 7 days (a restarted Space may install newer dependencies without a new
    commit)

  While the Space builds or starts, a run tests nothing and a later run picks it up. A broken
  Space (build or runtime error) fails the run. A sleeping Space is woken only if there is
  something to test. The client installs the `bioimageio.core` and `bioimageio.spec`
  requirements from the Space's `requirements.txt` and the `gradio_client` version that the
  Space's Gradio `sdk_version` pins (`scripts/ci.py requirements`).

  The run commits the results and the viewer tables to `main`, adds a work log row for each
  status change, and lists all tested versions in the run's summary. It fails if a version
  that passed before doesn't pass any more. To test selected versions, run the workflow
  manually (Actions → "Test on the Gradio Space" → "Run workflow"); with "force" it also
  re-tests up-to-date results.

GitHub disables scheduled workflows in public repositories after 60 days without activity;
re-enable them on the Actions page.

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

As of 2026-12-10 this is `bioimageio.core 0.12.1` → `bioimageio.spec==0.5.17.0`, so the
model format to use is `format_version: 0.5.17` (rule decided 2026-12-07, when it was
`bioimageio.core 0.12.0` → `bioimageio.spec==0.5.15.0` and format 0.5.15; packages published
before in 0.5.12 stay as they are). Validate and test with exactly those released versions,
not with local development installs.

Format versions follow a convention (decided 2026-12-07):

- The **patch** version of the format is updated on the fly when `bioimageio.spec` loads a
  description, so a description never needs a new upload for a patch release.
- The **minor** version may be kept (e.g. the packages published in 0.5.12 stay as they are),
  but updating to the latest is recommended, e.g. when publishing a new version anyway.
  Re-serializing to the latest format (as `push_to_hub` does) is therefore fine.
- Uploading with development versions of `bioimageio.core`/`bioimageio.spec` is an exception
  (see below).

> **Exception:** a package that needs a feature only the development versions implement
> (e.g. the `blockwise` flag of `custom` processing, format 0.5.16, before its release on
> 2026-12-08) uses that format and is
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
- If the network must see whole samples (e.g. instance normalization over the whole
  input), set `concatenable: false` on all non-batch input axes. Tools then split a
  sample into blocks only along the batch axis. Use `concatenable: applicable` only if
  blockwise results are meaningful but not reproducible within the tolerance.
- The `halo` is a trade-off that the package author decides: a larger halo gives better
  results at block borders, a smaller one faster inference. If in doubt, prefer the
  larger halo. The spec has no separate "required" and "recommended" halo.
- Post-processing runs on the output *including* the halo; it is cropped afterwards.
  Most steps benefit from the extra context. If a step should only consider the valid
  region (e.g. a size filter at the sample border), a `custom` step has to take the
  halo as an argument and implement this itself.
- Sample statistics for normalization (e.g. the percentiles of `scale_range`) are meant
  to be computed on the sample without the padding that tools add for the halo.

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
- **The description derives directly from a resource outside bioimage.io** (e.g. a Hub
  repo without `bioimageio.yaml`, or a Zenodo release in the original format): from
  model format 0.5.16 on (released, see guideline 3), set
  `parent: {url: <original resource URL>}`. Packages in older formats use `links` and the
  documentation instead. The model card
  still needs `base_model` added by hand for Hub repos (see above). Leave
  `base_model_relation` unset for packaging: the Hub has no value for "packaged", and
  we hope it adds a suitable one.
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
| `thefynnbe/xenopus-stardist3d-membrane` | `1.0` (commit `4e0878dc`) | results of the original workflow not reproduced | AI-generated package of `KapoorLabs-Copenhagen/xenopus-stardist3d-membrane-mari` (BSD-3), companion of the indexed nuclei model. Reproduces StarDist's own prediction (keras + ONNX pass from the Hub tag), but works only on 8-plane stacks, detects only part of the cells on public data (S-BIAD2969) and was apparently not used for the paper's membrane segmentation. Consider asking Varun Kapoor before publishing. Build scripts, review notes and logs: `build/` on the repo's `main`. Model card has `base_model`. |

## Work log

See [WORKLOG.md](WORKLOG.md).

## Open items

- [ ] GitHub CI (2026-12-11): set the repository secret `HF_TOKEN` (a Hugging Face token with
      write access to the dataset `bioimage-io/curated`) and check the first runs of both workflows.
      The first test run re-tests all versions once, because older results have no `server_commit`.
- [x] Replace `models/yzx9/stardist-2d-versatile-fluo-onnx` (and its generated test
      tensors) with `models/thefynnbe/stardist-2d-versatile-fluo/<version>` and update
      `index.json`.
- [x] Publish a new version of `thefynnbe/stardist-2d-versatile-fluo` with
      `stardist_postprocessing` (done: `2.0`, model format 0.5.12).
- [ ] Fix the missing `![` for output sample images in the `bioimageio.spec` model card
      template (`_hf_card.py:280`).
- [x] `push_to_hub`: add an option to keep the description's format version. Not needed
      (2026-12-07): updating to the latest format is recommended (guideline 3). Light packages:
      `local_files_only` is on `spec-bioimage-io` `dev`, unreleased.
- [ ] `push_to_hub`: allow setting `base_model` without a model-level `parent` that is a
      bioimage.io model, e.g. for a found repo that has no `bioimageio.yaml`. Since
      `parent: {url: …}` (format 0.5.16, `spec-bioimage-io` `dev` `f8906a62`) the card
      shows the URL as "Original resource" but sets no `base_model`. Derive it from
      `https://huggingface.co/<repo>` URLs?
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
      first attempt fails and returns `None`, so `test_model` errors have no details. Fixed on core
      `dev` (`400e151c`, not pushed as of 2026-12-10): `test()`/`load()` raise the server error of the upload
      attempt, and the server's `test_model` no longer loads the default weight format first, so a
      format that fails to load is reported in the summary. Release it, then redeploy the Space.
- [ ] `bioimageio.core`: `create_model_adapter` falls back to the next weight format only if
      constructing an adapter fails, but adapters load lazily (`adapter.load()`), so load-time
      errors (e.g. a missing dependency of a `pytorch_state_dict` architecture) don't fall back.
      The Gradio server's `predict` therefore fails for `thefynnbe/xsoma3d-nnunet-all-mixed` on the
      Space, although its `torchscript` and `onnx` weights work there.
- [ ] `bioimageio.core`: with default halo padding, `scale_range` percentiles were computed
      on the reflect-padded input. Decided (2026-12-07): statistics exclude the padding added
      for the halo. Committed on `dev` (`4eff8439`, 2026-12-08); release it.
- [ ] `stardist_postprocessing` runs on the padded output (as decided for post-processing), so
      with default halo padding it finds objects in the reflect-padded border (StarDist 2D
      `2.0`: 74 instead of 65). The label IDs shift, so 21% of the label pixels differ from the
      test output, although only 0.7% differ after matching labels. Should the built-in step
      take the halo into account (e.g. drop objects centered in the halo)?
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
- [x] `thefynnbe/xsoma3d-nnunet-all-mixed` uses model format 0.5.16 (unreleased at upload; needed
      for the `blockwise` flag of `custom` processing). Re-tested 2026-12-10 with the released core
      0.12.1 / spec 0.5.17.0: passes for all three weight formats.
- [ ] `bioimage-io-gradio-server` Space: add `dynamic_network_architectures` to its
      `requirements.txt`, so the `pytorch_state_dict` weights of `thefynnbe/xsoma3d-nnunet-all-mixed`
      can be loaded there (remote test 2026-12-10 failed on the import).
- [ ] `bioimageio.core` 0.12.1: remote prediction pipelines can't serialize `custom` processing
      (`CustomProcessingBlockwise cannot be serialized` in `_serialize_applied_ops`), so remote
      `predict` on the Space fails for `thefynnbe/cochlea-ihc-unet2d` `1.0` (2026-12-11), although
      `test_model` passes. Likely the same for every package with a `custom` step.
- [x] `bioimageio.core`: in padded/tiled prediction, post-processing runs before the input padding
      (halo) is cropped, so samplewise steps see reflect-padded content at the sample border (e.g.
      an extra soma at the border of a tiled XSoma3D nnU-Net prediction). Decided (2026-12-07):
      intended; post-processing handles the halo itself (guideline 4).
- [ ] `thefynnbe/xsoma3d-nnunet-all-mixed`: decide whether `xsoma3d_instances` should take the
      halo as an argument and drop objects that lie only in the padded border (new version).
- [ ] `bioimageio.core` `StardistPostprocessing3D` asserts `labels.dtype == np.int32`, which
      fails with an empty `AssertionError` when NMS finds no object. Fixed on `dev` (`776f7fa7`,
      early return); `tests/test_ops_stardist.py::test_stardist_no_objects` passes on `dev` and
      fails with 0.12.0 (checked 2026-12-08). Release it.
- [x] `bioimageio.spec` `resolve_huggingface_source`: resolve the index ids
      `huggingface/bioimage-io/curated/models/<user>/<repo>[/<version>]` to the copies in
      this dataset (local `spec-bioimage-io`, `dev`, uncommitted; 2026-12-07).
- [ ] Release the `bioimageio.spec` resolver change for index ids (committed on `dev`).
- [ ] CellMap candidates (`candidates/cellmap-*`, see `candidates/cellmap-common/NOTES.md`):
      review and decide how to publish (`thefynnbe/cellmap-<repo>`, `base_model: cellmap/<repo>`);
      blocked on the two `bioimageio.core` issues below (still present in 0.12.1, re-checked
      2026-12-10; packages updated to format 0.5.17). Ask the authors about training data and the
      affinity offset convention.
- [ ] `bioimageio.core`: `AxisInfo.create` sets `AxisSize(min=size.offset + 1)` for size references,
      which raises for negative offsets (valid-convolution outputs). Fixed on core `dev` (`ee630e01`,
      not pushed as of 2026-12-10; minimum 1 for negative offsets); release it.
- [ ] `bioimageio.core`: support blockwise prediction for outputs smaller than their input blocks
      (negative `size.offset`, halo already cropped by the model).
- [ ] `bioimageio.core` ONNX backend passes all available providers to onnxruntime, so on
      macOS CoreML (reduced precision) is used by default and reproducibility tests fail.
      Consider preferring `CPUExecutionProvider` for tests.
- [x] Commit the `concatenable: false` documentation in `bioimageio.spec` (`99f62e4c`).
- [ ] `bioimageio.core`: rescale inputs (and outputs) to the voxel size given by the input axes'
      `scale`: `RescaleOp` and `predict(..., rescale="none" | "auto" | "only-inputs" |
      "inputs-and-outputs")`, planned 2026-12-07 (TODO note above `predict` in
      `core-bioimage-io-python/src/bioimageio/core/prediction.py`, uncommitted). Packages that
      need rescaled input (e.g. `thefynnbe/xsoma3d-stardist3d-mice-dgc`) already state the
      expected voxel size in `scale`.
- [ ] `bioimageio.spec`: accept other hashes than sha256 (e.g. md5 from Zenodo). Not urgent;
      TODO note at `FileDescr.sha256` (`spec-bioimage-io` `dev`, uncommitted, 2026-12-07).
- [ ] `bioimageio.spec`: mark (or infer) label outputs, for label-aware reproducibility tests,
      nearest-neighbor rescaling and stitching. TODO note at `OutputTensorDescr` (model v0_5,
      `dev`, uncommitted, 2026-12-07) with options: infer semantic labels from
      `NominalOrOrdinalDataDescr`, instance labels from label-producing post-processing, and an
      explicit marker for the rest.
- [ ] Review the 2026-12-08 candidates (see work log and each `NOTES.md`) and decide how to proceed:
      `ufish-general` (normalization: 99.99th percentile, clip at 2, min-max; fine-tuned models and 3D too?),
      `fibsemos-drosophila-follicle-cells` and `fibsemos-chlamydomonas` (author Sven Klumpe, cite
      Perez et al. 2026, bioRxiv; open: longer trainings? Drosophila min size 1024²).
      `xenopus-stardist3d-membrane`: uploaded as a private repo (see "Private repositories").
- [ ] Candidates for a next round, unblocked by the 2026-12-08 review:
      `AllenInstitute/aind-brain-tissue-segmentation` (fixed 1024² input, resizing left to the user),
      `vanvalenlab/cellsam3` (segmentation models on their own; tracking models separately).
- [ ] Ask the InstanSeg authors to publish their bioimage.io packages in the bioimage.io collection
      (only GitHub releases and a third-party Hub mirror exist).
- [ ] Commit the `InputTensorDescr.pad` and `test_tensor` docstring fix in `bioimageio.spec` (`dev`,
      uncommitted, 2026-12-08; also the JSON schema): halo padding applies to blockwise and whole-sample
      prediction (by design); only the test tensors reproduce without padding. The old docstring said
      non-blockwise prediction pads only axes with a `pad` specification.
- [ ] Commit the `predict()` docstring note in `bioimageio.core` (`dev`, uncommitted, 2026-12-08): lazy
      outputs of a prediction pipeline must be computed before the pipeline is closed (by design).
- [ ] Review and commit `zero_mean_unit_variance` with `scale: mad` (`spec-bioimage-io` and
      `core-bioimage-io-python` `dev`, uncommitted, 2026-12-08); MAD statistics can be precomputed
      (e.g. on a center region) and passed via `fixed_dataset_statistics`.
- [ ] `bioimageio.spec`: no `custom` preprocessing, so U-FISH's outlier-dependent scaling stays
      approximate (99.99th percentile, clip at 2, min-max: 99% spot agreement). easymode cryo-ET models (`mgflast/easymode`, 2026-12-08 work log) still need
      the planned `RescaleOp` as a preprocessing step **after** the normalization (they normalize at the
      native pixel size, then rescale to 10 Å). Measured 2026-12-08 (`candidates/easymode-normalization-study`):
      whole-sample mean / 1.4826·MAD statistics, also computed after rescaling, give Dice ≥ 0.999 to easymode's
      own (GroupNorm absorbs the scale; centers agree within 0.002 MAD), so neither precomputed statistics
      nor the rescaling order are needed in practice; packaging would mainly need the ONNX conversion.
- [ ] `bioimageio.spec`: models that are pipelines of several networks with prompting (CellSAM/CellSAM3:
      detector boxes as SAM prompts; CytoNucs: nested StarDist levels with prompted refinement) cannot be
      described as one model; only single forward passes with fixed processing. Their networks may be
      packaged separately (e.g. CellSAM3 segmentation and tracking models, see candidates above).
- [ ] `bioimageio.spec` validation: an invalid input tensor (e.g. description > 128 characters) also
      yields a misleading "Invalid tensor axis reference" error for outputs referencing it.
