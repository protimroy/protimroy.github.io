#!/usr/bin/env bash
# Build and publish all selected websites locally; no GitHub Actions compilation.
set -Eeuo pipefail
repos=(protimroy.github.io pro-log engineering-log)
if (($#)); then repos=("$@"); fi
base_dir="${SITES_DIR:-$HOME/Documents}"
zig="${ZIG:-$HOME/Documents/zig-x86_64-linux-0.15.0-dev.885+e83776595/zig}"
if [[ ! -x "$zig" ]]; then zig="$(command -v zig)"; fi
export PATH="$(dirname "$zig"):$PATH"
command -v uv >/dev/null
command -v rsync >/dev/null
tmp="$(mktemp -d)"
declare -a opened_repos=() opened_paths=()
cleanup() {
  for ((i=${#opened_paths[@]}-1;i>=0;i--)); do
    git -C "${opened_repos[i]}" worktree remove --force "${opened_paths[i]}" >/dev/null 2>&1 || true
  done
  rm -rf -- "$tmp"
}
trap cleanup EXIT
mkdir -p "$tmp/source" "$tmp/published"
# All builds and validations finish before any push.
uv run --no-project --with playwright==1.65.3 python -m playwright install chromium
for repo in "${repos[@]}"; do
  case "$repo" in protimroy.github.io|pro-log|engineering-log) ;; *) echo "Unknown site: $repo" >&2; exit 2;; esac
  localrepo="$base_dir/$repo"
  if [[ ! -d "$localrepo/.git" && ! -f "$localrepo/.git" ]]; then
    mkdir -p "$base_dir"
    git clone "https://github.com/protimroy/$repo.git" "$localrepo"
  fi
  git -C "$localrepo" fetch origin master gh-pages
  source="$tmp/source/$repo"
  pages="$tmp/published/$repo"
  git -C "$localrepo" worktree add --detach "$source" origin/master
  opened_repos+=("$localrepo"); opened_paths+=("$source")
  git -C "$localrepo" worktree add --detach "$pages" origin/gh-pages
  opened_repos+=("$localrepo"); opened_paths+=("$pages")
  (
    cd "$source"
    echo "=== Validating $repo at $(git rev-parse --short HEAD) ==="
    python3 scripts/test-public-discovery.py
    python3 scripts/check-publishing.py --zig "$zig" --expect-markdown-tables
    "$zig" build site
    python3 scripts/public-discovery.py
    python3 scripts/check-discovery-output.py
    uv run --no-project --with playwright==1.65.3 python scripts/check-mobile.py
    touch build/.nojekyll
    test -f build/index.html
    # For the apex domain, do not publish without the required CNAME.
    if [[ "$repo" == protimroy.github.io ]]; then test -s build/CNAME; fi
    mkdir -p "$base_dir/publishing-reports/$repo"
    cp -a runs/mobile-audit/. "$base_dir/publishing-reports/$repo/"
  )
  rsync -a --delete --exclude='/.git' "$source/build/" "$pages/"
  git -C "$pages" add -A
  if ! git -C "$pages" diff --cached --quiet; then
    git -C "$pages" commit -m "Publish validated source $(git -C "$source" rev-parse --short HEAD)"
  fi
done
# Check that no source branch moved during validation.
for repo in "${repos[@]}"; do
  localrepo="$base_dir/$repo"
  git -C "$localrepo" fetch origin master gh-pages
  test "$(git -C "$tmp/source/$repo" rev-parse HEAD)" = "$(git -C "$localrepo" rev-parse origin/master)"
  git -C "$tmp/published/$repo" merge-base --is-ancestor "$(git -C "$localrepo" rev-parse origin/gh-pages)" HEAD
done
# No force pushes: a concurrent deployment is rejected by Git.
for repo in "${repos[@]}"; do
  git -C "$tmp/published/$repo" push origin HEAD:refs/heads/gh-pages
  echo "Published $repo: $(git -C "$tmp/published/$repo" rev-parse HEAD)"
done
echo "Local browser reports: $base_dir/publishing-reports"
echo "GitHub Pages must still deploy the generated branches."
