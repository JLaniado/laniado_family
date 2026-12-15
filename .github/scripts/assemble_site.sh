#!/bin/bash
# Copy what the Pages deploy publishes into a folder (the same exclusions as .github/workflows/pages.yml).
#   .github/scripts/assemble_site.sh _site
set -e
out="${1:?folder}"
mkdir -p "$out"
tar --exclude='./.*' --exclude=./_site --exclude=./_preview --exclude=./_site-shots --exclude=./source-documents \
    --exclude=./_build --exclude=./inbox-worker --exclude=./data --exclude=./docs --exclude=./CLAUDE.md \
    --exclude=./AGENTS.md -cf - . | tar -xf - -C "$out"
