"""Check that every file of a local package folder is identical to its copy on the Hub.

    python -I scripts/verify_uploaded.py <package dir> <repo id> <commit>

Prints one line per local file: OK (identical), DIFF, or MISSING (not on the Hub).
Exit code 0 only if all files are OK.
"""

import hashlib
import sys
from pathlib import Path

from huggingface_hub import HfApi, RepoFile

pkg, repo, commit = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
api = HfApi()
files = sorted(p for p in pkg.rglob("*") if p.is_file())
paths = [f"package/{p.relative_to(pkg).as_posix()}" for p in files]
info = {
    i.path: i for i in api.get_paths_info(repo, paths, revision=commit, expand=True)
}
bad = 0
for p, hp in zip(files, paths):
    local = hashlib.sha256(p.read_bytes()).hexdigest()
    i = info.get(hp)
    if i is None:
        status = "MISSING"
    elif isinstance(i, RepoFile) and i.lfs is not None:
        status = "OK" if i.lfs.sha256 == local else "DIFF"
    else:
        remote = hashlib.sha256(
            Path(api.hf_hub_download(repo, hp, revision=commit)).read_bytes()
        ).hexdigest()
        status = "OK" if remote == local else "DIFF"
    bad += status != "OK"
    print(f"{status:8s} {hp}")
sys.exit(1 if bad else 0)
