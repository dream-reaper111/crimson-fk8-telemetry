#!/usr/bin/env bash
# Create one private GitHub repository, push the release and verify the remote SHA.
set -euo pipefail
cd -- "$(dirname -- "$0")"
export GH_HOST=github.com
unset GH_REPO
die(){ printf '%s\n' "$*" >&2; exit 1; }
name=${1:-crimson-fk8-telemetry}
[[ $name =~ ^[A-Za-z0-9][A-Za-z0-9._-]{0,89}$ ]] || die "Supply a simple repository name only."
for tool in git gh python3 sha256sum; do
  command -v "$tool" >/dev/null || die "Missing $tool. On Pop!_OS run sudo apt install git gh python3 coreutils"
done
[[ -z ${GIT_DIR:-} && -z ${GIT_WORK_TREE:-} && -z ${GIT_INDEX_FILE:-} ]] || die "Unset custom Git paths before publishing."
if [[ ! -e .git ]] && git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  die "Extract the release outside other Git repositories."
fi
sha256sum --check --quiet SHA256SUMS || die "Release files changed. Extract a fresh copy."
python3 -m unittest discover -s tests
if command -v node >/dev/null; then node tests/test_ui.cjs; else echo "Node.js unavailable. Skipping optional UI smoke test."; fi
if ! gh auth status --hostname github.com >/dev/null 2>&1; then
  gh auth login --hostname github.com --git-protocol https --web
fi
account=$(gh api user --jq '.login')
number=$(gh api user --jq '.id')
[[ $account =~ ^[A-Za-z0-9-]+$ && $number =~ ^[0-9]+$ ]] || die "Could not confirm GitHub identity."
repo="$account/$name"
url="https://github.com/$repo.git"
printf 'Publishing the dashboard and car photo to private repository %s\n' "$repo"
if [[ ! -e .git ]]; then
  git init -q
  git symbolic-ref HEAD refs/heads/main
  git config --local user.name "$account"
  git config --local user.email "$number+$account@users.noreply.github.com"
  while read -r digest path; do git add -- "$path"; done < SHA256SUMS
  git add -- SHA256SUMS
  git commit -qm "Release Crimson FK8 V8 Night Run telemetry dashboard"
  git config --local fk8.initial "$(git rev-parse HEAD)"
fi
[[ $(git config --local --get fk8.initial || true) == "$(git rev-parse HEAD)" ]] || die "This is not a fresh release checkout. Use normal Git commands for later updates."
[[ $(git branch --show-current) == main ]] || die "Expected branch main."
if git remote get-url origin >/dev/null 2>&1; then
  [[ $(git remote get-url --push origin) == "$url" ]] || die "Origin mismatch. No push attempted."
else
  gh repo create "$repo" --private --description "Crimson FK8 V8 | Night Run telemetry, data logging and session analysis" || die "Creation failed. Existing repos are never overwritten. Retry with bash publish.sh another-name"
  git remote add origin "$url"
fi
[[ $(gh api "repos/$repo" --jq '.private') == true ]] || die "Could not verify private visibility. Push cancelled."
gitgh(){ git -c credential.helper= -c 'credential.https://github.com.helper=!gh auth git-credential' "$@"; }
gitgh push -u origin main
local_id=$(git rev-parse HEAD)
remote_id=$(gitgh ls-remote --exit-code origin refs/heads/main | cut -f1)
[[ "$remote_id" == "$local_id" ]] || die "Remote commit could not be verified."
printf 'Verified %s on private main\nhttps://github.com/%s\n' "$local_id" "$repo"
