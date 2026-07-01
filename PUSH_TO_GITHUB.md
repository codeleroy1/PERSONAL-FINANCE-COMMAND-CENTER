# Publishing to GitHub — the last step

This folder is **already a committed git repository** (the ZIP ships with its `.git` history), so it's ready to push as‑is. Pick whichever path fits you. The pre‑publish checklist at the bottom takes 30 seconds — do it once.

---

## Option 1 · One command (easiest)

From inside the unzipped folder:

```bash
./setup_github.sh
```

It offers to stamp the commit with **your** name/email, asks for your GitHub username + repo name + visibility, then:
- if you have the **GitHub CLI** (`gh`), it creates the repo and pushes automatically;
- if not, it sets the remote and prints the exact two lines to finish.

*(On Windows, run it in Git Bash or WSL, or follow Option 2.)*

## Option 2 · Manual git (no script)

```bash
cd finance-command-center
# optional: make the commit yours
git config user.name  "Your Name"
git config user.email "you@example.com"
git commit --amend --reset-author --no-edit

git branch -M main
git remote add origin https://github.com/<YOUR_USERNAME>/finance-command-center.git
git push -u origin main
```
First create an **empty** repo at <https://github.com/new> named `finance-command-center` — **do not** add a README, license, or `.gitignore` (this repo already has them). If pushing over HTTPS asks for a password, use a **Personal Access Token** (<https://github.com/settings/tokens>), not your account password.

## Option 3 · No terminal at all (web upload)

1. Create an empty repo at <https://github.com/new> (name it `finance-command-center`).
2. On the new repo page, click **“uploading an existing file.”**
3. **Drag the unzipped folder's contents** (not the outer folder) into the browser, commit, done.

> This path won't include commit history, but the files — including `assets/` screenshots and the mock example — upload exactly as‑is.

---

## Before you go public — 30‑second checklist

- [ ] `git status` and `git ls-files` show **only mock data** (persona "Alex Morgan"). No real balances, statements, or CSVs.
- [ ] The `.gitignore` already blocks `data/`, `statements/`, `*.csv` (except the mock example), `*.pdf`, and rendered dashboards.
- [ ] No real names/emails you don't want public (re‑author the commit in Option 1/2 if needed).

## Nice finishing touches (after first push)

- **Description:** *An AI‑orchestrated, vendor‑agnostic personal‑finance data pipeline — turns YNAB / Rocket Money / Truthifi / Copilot / statements / screenshots into a single decision‑ready dashboard.*
- **Topics:** `llm` `mcp` `data-pipeline` `personal-finance` `etl` `fintech` `proof-of-concept` `ynab` `claude`
- Pin it on your profile as a portfolio piece.
- The included CI (`.github/workflows/lint.yml`) runs the utility smoke tests on every push.
