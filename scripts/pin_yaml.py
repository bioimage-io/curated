"""Write the copy of a published package description for this repo (models/<user>/<repo>/<version>/).

    python3 scripts/pin_yaml.py <package dir> <repo id> <commit sha> <out yaml>

Every relative `source:` in <package dir>/bioimageio.yaml (files uploaded to `package/` on the Hub)
becomes https://huggingface.co/<repo>/resolve/<commit>/package/<file>?download=true, followed by
its sha256 (computed from the local file, which is identical to the uploaded one; an existing
sha256 line must match). Absolute URLs
are left unchanged; they must already carry a sha256. Text-based so formatting and comments stay.
"""

import hashlib
import re
import sys
from pathlib import Path

pkg, repo, commit, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4])
assert re.fullmatch(r"[0-9a-f]{40}", commit)
lines = (pkg / "bioimageio.yaml").read_text().splitlines()
res: list[str] = []
pat = re.compile(r"^(?P<indent>\s*)(?P<dash>- )?source: (?P<src>\S+)\s*$")
skip: set[int] = set()
for i, line in enumerate(lines):
    if i in skip:
        continue
    m = pat.match(line)
    if not m or "://" in m["src"]:
        res.append(line)
        continue
    f = pkg / m["src"]
    assert f.is_file(), f
    url = f"https://huggingface.co/{repo}/resolve/{commit}/package/{m['src']}?download=true"
    res.append(f"{m['indent']}{m['dash'] or ''}source: {url}")
    key_indent = m["indent"] + ("  " if m["dash"] else "")
    digest = hashlib.sha256(f.read_bytes()).hexdigest()
    nxt = lines[i + 1] if i + 1 < len(lines) else ""
    # keep an existing hash only if it matches the file
    if nxt.strip().startswith("sha256:"):
        assert nxt.split(":", 1)[1].strip() == digest, f"sha256 mismatch for {f}"
        skip.add(i + 1)
    res.append(f"{key_indent}sha256: {digest}")
out.parent.mkdir(parents=True, exist_ok=True)
_ = out.write_text("\n".join(res) + "\n")
print(out, hashlib.sha256(out.read_bytes()).hexdigest())
