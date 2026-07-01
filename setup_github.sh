#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# setup_github.sh — publish this repo to GitHub in one step.
# Works with the GitHub CLI (`gh`) if installed; otherwise sets up the remote
# and walks you through the two-line manual push.
# ---------------------------------------------------------------------------
set -euo pipefail

echo "Finance Command Center → GitHub"
echo "--------------------------------"

# 1) make sure we're a git repo (the ZIP ships with history, but just in case)
if [ ! -d .git ]; then
  git init -q
  git add -A
  git commit -qm "Finance Command Center — initial commit"
fi
git branch -M main

# 2) optionally stamp the commit with YOUR identity (so your portfolio shows you)
read -r -p "Set the commit author to your own name/email? [Y/n] " REAUTH
REAUTH=${REAUTH:-Y}
if [[ "$REAUTH" =~ ^[Yy]$ ]]; then
  if ! git config user.name >/dev/null; then
    read -r -p "  Your name:  " GN; git config user.name "$GN"
  fi
  if ! git config user.email >/dev/null; then
    read -r -p "  Your email: " GE; git config user.email "$GE"
  fi
  git commit --amend --reset-author --no-edit -q
  echo "  ✓ commit re-authored as $(git config user.name) <$(git config user.email)>"
fi

# 3) collect repo details
read -r -p "GitHub username: " GH_USER
read -r -p "Repo name [finance-command-center]: " GH_REPO
GH_REPO=${GH_REPO:-finance-command-center}
read -r -p "Visibility [public/private] (default public): " GH_VIS
GH_VIS=${GH_VIS:-public}

# 4) publish
if command -v gh >/dev/null 2>&1; then
  echo "→ Using GitHub CLI to create and push..."
  gh repo create "$GH_REPO" --"$GH_VIS" --source=. --remote=origin --push
  echo "✓ Done. Opening the repo..."
  gh repo view --web || true
else
  echo "→ GitHub CLI not found. Setting the remote for a manual push."
  git remote remove origin 2>/dev/null || true
  git remote add origin "https://github.com/$GH_USER/$GH_REPO.git"
  cat <<EOF

Almost there — two steps:
  1) Create an EMPTY repo named "$GH_REPO" at https://github.com/new
     (do NOT add a README, license, or .gitignore — this repo already has them)
  2) Push it:
       git push -u origin main

  (If prompted for a password, use a Personal Access Token, not your account
   password: https://github.com/settings/tokens )
EOF
fi
