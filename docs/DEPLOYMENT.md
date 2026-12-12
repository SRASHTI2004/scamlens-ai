# Deployment

The free public demo uses the existing JavaScript engine. The build copies the app shell and shared rules into a static directory and enables browser-only mode. Analysis text stays in browser memory. GitHub Pages serves the files over HTTPS and has no Python server, database, API tokens or billing setup for this public-repository workflow. FastAPI is available for local demonstrations and runs on loopback by default.

## Local preview, including repository-style URL paths

From the project root:

```powershell
python scripts/build_static.py
python -m http.server 8010 --bind 127.0.0.1 --directory dist
```

Open http://127.0.0.1:8010/scamlens/ . Try the refund and Hindi OTP examples, then open Practice. After a successful first visit, the service worker can cache the shell for offline use. A fresh browser needs network access for its first visit.

## Publish from your signed-in PowerShell

Run from the workspace root. The target is the public repository `SRASHTI2004/scamlens-ai`. The public GitHub Pages workflow provides free hosting. Use the repository lookup to confirm that any existing target is public and belongs to this project before pushing. If the lookup returns 404 after successful sign-in, create an empty public repository. If a push reports divergent history, stop and reconcile the existing project history before retrying.

```powershell
gh auth login --hostname github.com --git-protocol https --web
$account = gh api user | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or $account.login -ne 'SRASHTI2004') { throw 'Sign in as SRASHTI2004 before publishing.' }
gh auth setup-git
$repo = 'SRASHTI2004/scamlens-ai'
gh repo view $repo --json nameWithOwner,visibility,description,url
```

Only if the lookup returned 404, run `gh repo create $repo --public --description "ScamLens AI by NeuralNova for Snow Code 2026"`. Then commit and push the reviewed release. The one-command Git identity setting below keeps the local private author email out of new public commits.

```powershell
$email = "$($account.id)+$($account.login)@users.noreply.github.com"
git add -u
git add -- .github/workflows/pages.yml HACKATHON.md docs/DEPLOYMENT.md docs/screenshots/1[1-6]-*.png scripts/build_static.py scripts/smoke_release.py scripts/package_source.py scripts/finalize_public_release.py
git diff --cached --stat
git -c "user.email=$email" commit -m "Prepare ScamLens AI public release"
git push "https://github.com/$repo.git" HEAD:main
```

After the push succeeds, select **Settings > Pages > Build and deployment > Source > GitHub Actions** for the target repository. Dispatch the existing workflow and wait for success.

```powershell
gh workflow run pages.yml --repo $repo --ref main
gh run list --repo $repo --workflow pages.yml --limit 3
```

Open the dispatched run from the list or use `gh run watch <run-id> --repo $repo --exit-status`. Once GitHub reports success, open its deployment URL in a private browser window. Try the English Refund, Hindi OTP and Hinglish examples. Open a highlighted phrase, complete one Practice scenario, and check the layout at a mobile width. In DevTools confirm there are no failed app assets or unexpected console errors and checking a message sends no analysis request. Once the worker controls the page, try an offline reload with a sample deep link. A first visit needs network access.

Run the finalizer after those public browser checks. It requires an anonymous public repository response and compares every hosted app file to the local static build before adding real external hyperlink relationships on the existing title slide. It updates the README and submission docs and rebuilds the source ZIP. If Pages is still propagating, wait and rerun.

```powershell
python scripts/finalize_public_release.py
if ($LASTEXITCODE -ne 0) { throw 'Public verification or packaging failed. Resolve the reported error and retry.' }
git add -- README.md SUBMISSION_CHECKLIST.md docs/PROJECT_DESCRIPTION.md submission-assets/SnowCode2026_NeuralNova.pptx
git -c "user.email=$email" commit -m "Add verified repository and live demo links"
git push "https://github.com/$repo.git" HEAD:main
```

Follow the [submission checklist](../SUBMISSION_CHECKLIST.md) to review the presentation in PowerPoint and replace the Drive version.

[GitHub Pages setup](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) | [Pages REST API](https://docs.github.com/en/rest/pages/pages#create-a-github-pages-site)
