#!/usr/bin/env bash
# Opens a pull request to main for a branch that a workflow has just pushed, then starts the
# checks on it. Main only takes changes through pull requests, and a pull request opened by a
# workflow doesn't start the usual checks, so this starts "Site checks" and "Review gates" itself.
#
#   .github/scripts/open_bot_pr.sh <branch> <title> <body>
#
# Writes url=<link> to $GITHUB_OUTPUT: the pull request, or, if GitHub refused to open one, the page
# where a person can open it. Needs GH_TOKEN with contents, pull-requests and actions write.
set -euo pipefail
branch=$1 title=$2 body=$3
repo=${GITHUB_REPOSITORY:?}

if url=$(gh api "repos/$repo/pulls" -f base=main -f head="$branch" -f title="$title" -f body="$body" --jq .html_url 2>/tmp/pr-error); then
  n=${url##*/}
  for wf in site-checks.yml review-gates.yml; do
    gh workflow run "$wf" --ref "$branch" -f pr="$n" ||
      echo "::warning::Couldn't start $wf on $url. Run it from the Actions tab on branch $branch with pr=$n."
  done
  echo "Opened $url" | tee -a "$GITHUB_STEP_SUMMARY"
else
  cat /tmp/pr-error >&2
  url="https://github.com/$repo/compare/main...$branch?expand=1"
  echo "::warning::GitHub didn't let this workflow open the pull request. Open it here: $url (to let workflows open them, turn on Settings > Actions > General > Allow GitHub Actions to create and approve pull requests)."
fi
echo "url=$url" >> "$GITHUB_OUTPUT"
