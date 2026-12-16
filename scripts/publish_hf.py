"""Upload a prepared bioimage.io package folder to a new Hugging Face model repo and tag it.

    python -I scripts/publish_hf.py <prep dir> <repo id> <version> [private]

<prep dir> holds the model card README.md, images/ and package/ (as prepared by
bioimageio.spec._hf.push_to_hub(..., prep_only_no_upload=True), with package/bioimageio.yaml
replaced by the original description).
"""

import json
import re
import sys
from pathlib import Path

from huggingface_hub import HfApi

prep, repo, version = sys.argv[1:4]
private = len(sys.argv) > 4 and sys.argv[4] == "private"
yaml_text = (Path(prep) / "package" / "bioimageio.yaml").read_text()
format_version_match = re.search(
    r"^format_version: *'?([0-9.]+)", yaml_text, re.MULTILINE
)
assert format_version_match is not None
format_version = format_version_match.group(1)
api = HfApi()
_ = api.create_repo(repo, repo_type="model", exist_ok=False, private=private)
ci = api.upload_folder(
    folder_path=prep,
    repo_id=repo,
    repo_type="model",
    commit_message=f"bioimage.io package {version} (AI-generated, model format {format_version})",
)
api.create_tag(
    repo,
    tag=version,
    revision=ci.oid,
    tag_message=f"bioimage.io package version {version}",
)
sha = api.model_info(repo, revision=version).sha
date = next(c for c in api.list_repo_commits(repo) if c.commit_id == sha).created_at
print(
    json.dumps(
        {
            "repo": repo,
            "private": private,
            "version": version,
            "commit": sha,
            "created_at": date.isoformat(),
            "files": sorted(api.list_repo_files(repo)),
        },
        indent=1,
    )
)
