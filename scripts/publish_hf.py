"""Upload a prepared bioimage.io package folder to a new Hugging Face model repo and tag it.

    python -I scripts/publish_hf.py <prep dir> <repo id> <version> [private]

<prep dir> holds the model card README.md, images/ and package/ (as prepared by
bioimageio.spec._hf.push_to_hub(..., prep_only_no_upload=True), with package/bioimageio.yaml
replaced by the original format-0.5.12 description).
"""

import json
import sys

from huggingface_hub import HfApi

prep, repo, version = sys.argv[1:4]
private = len(sys.argv) > 4 and sys.argv[4] == "private"
api = HfApi()
api.create_repo(repo, repo_type="model", exist_ok=False, private=private)
ci = api.upload_folder(
    folder_path=prep,
    repo_id=repo,
    repo_type="model",
    commit_message=f"bioimage.io package {version} (AI-generated, model format 0.5.12)",
)
api.create_tag(repo, tag=version, revision=ci.oid, tag_message=f"bioimage.io package version {version}")
sha = api.model_info(repo, revision=version).sha
date = [c for c in api.list_repo_commits(repo) if c.commit_id == sha][0].created_at
print(json.dumps({"repo": repo, "private": private, "version": version, "commit": sha, "created_at": date.isoformat(),
                  "files": sorted(api.list_repo_files(repo))}, indent=1))
