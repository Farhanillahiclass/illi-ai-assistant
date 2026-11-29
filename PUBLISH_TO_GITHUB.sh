#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/Farhanillahiclass/illi-ai-assistant.git"
BRANCH="main"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="$(mktemp -d)"
cleanup() { rm -rf "$WORK"; }
trap cleanup EXIT

command -v git >/dev/null 2>&1 || { echo "Git is required."; exit 1; }

echo "Cloning the existing repository to preserve its history..."
git clone --branch "$BRANCH" "$REPO_URL" "$WORK/repo"
cd "$WORK/repo"

echo "Replacing repository files with this cleaned ILLI project..."
find . -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +
cp -a "$ROOT"/. .

git add -A
if git diff --cached --quiet; then
  echo "No changes to publish."
  exit 0
fi

git config user.name "${GIT_AUTHOR_NAME:-Muhammad Farhan}"
if [[ -n "${GIT_AUTHOR_EMAIL:-}" ]]; then
  git config user.email "$GIT_AUTHOR_EMAIL"
fi
git commit -m "Release ILLI AI v3.0 — refreshed project and documentation"

echo "Pushing to GitHub..."
git push origin "$BRANCH"
echo "Published successfully: $REPO_URL"
