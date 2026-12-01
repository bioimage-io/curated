# Work log: `thefynnbe/ambitious-sloth`

HyLFM-Net (light-field reconstruction). Hub repo:
<https://huggingface.co/thefynnbe/ambitious-sloth>.

## Pinned commits

Every copy references Hub files by the full commit hash, not by branch or tag name.
Tag `1.3` → [`9af5e69c`](https://huggingface.co/thefynnbe/ambitious-sloth/commit/9af5e69cb7095f2b2d51729917504fccea15ac7d)
(pinned 2026-11-30; before: `resolve/1.3` URLs).

## `main` updates

The `main` copy references files at the full commit that `main` pointed to at the time of the
update. It does not follow `main`.

| Date (UTC) | Pinned commit | Same package as | Note |
| --- | --- | --- | --- |
| 2026-11-30 | [`ec99d77f`](https://huggingface.co/thefynnbe/ambitious-sloth/commit/ec99d77f40a0f08369885a354a6186af32ebe9a9) | — | first pinned update (before: `resolve/main` URLs) |

## Versions

### `main`, `1.3` (2026-11-30)

- Copies of the Hub `package/bioimageio.yaml`, with relative file references replaced by
  `resolve` URLs into the respective revision. Verified that every file exists and that its
  sha256 matches.
- Removed `config.bioimageio.thumbnails`: it referenced a `cover.thumbnail.png` that
  doesn't exist in either revision.
- Fixed the id typo `ambitous` → `ambitious`.
- Not indexed: tag `1.2` and branch `draft` (see the open items in the root README).
- Still model format 0.5.7.

## Tests

| Date (UTC) | Version | Server | Result |
| --- | --- | --- | --- |
| 2026-11-30 | `1.3` | `bioimage-io/bioimage-io-gradio-server` (core 0.11.0), `/test_model` | passed |
| 2026-11-30 | `1.3` | same, remote `predict` with dev2 (core 0.12.0) client | not run: client/server protocol mismatch |
| 2026-11-30 | `main`, `1.3` | local server, dev2 (core 0.12.0 + spec `dev` `cdd0f4ac`), `/test_model` | passed |
| 2026-11-30 | `main`, `1.3` | same, remote `predict` on test inputs | passed: max \|Δ\| 1e-6 |
| 2026-11-30 | `main`, `1.3` (pinned) | Space `fde9c633` (core 0.12.0, spec 0.5.15.0), `scripts/remote_test.py` → `tests/gradio-space.json` | `test_model` passed; `predict` passed (max \|Δ\| 5e-7) |
| 2026-11-30 | `main`, `1.3` (pinned) | local server, dev2 → `tests/gradio-local-dev2.json` | `test_model` passed; `predict` passed (max \|Δ\| 1e-6) |

The first Space run of `main` returned no validation summary, probably because the Space restarted during the redeploy at 22:48Z. A rerun passed.
