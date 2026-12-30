#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

version=$(sed -nE 's/^version *= *"([0-9][0-9A-Za-z.+_-]*)"$/\1/p' pyproject.toml)
name="tlemma-enum-${version:?Missing project version in pyproject.toml}"
mkdir -p dist
tmp=$(mktemp -d dist/.zenodo.XXXXXXXX)
trap 'rm -rf -- "$tmp"' EXIT
mkdir "$tmp/$name"

git ls-files -z --error-unmatch -- README.md LICENSE pyproject.toml uv.lock \
  tlemma_enum examples tests |
  while IFS= read -r -d '' file; do
    if [[ -L $file ]]; then
      echo "Refusing to archive symlink $file" >&2
      exit 1
    fi
    cp --parents -- "$file" "$tmp/$name/"
  done

(cd "$tmp" && zip -q -r -D -T "$name.zip" "$name")
mv "$tmp/$name.zip" dist/
echo "$PWD/dist/$name.zip"
