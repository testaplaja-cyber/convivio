FINAL CHECKLIST — Finish commit / push / PR

Follow these steps from the repository root (`C:\Users\samue\OneDrive\Desktop\CONVIVIO`).

1) Quick verification (optional)

```powershell
# Run tests headless
$pythonExe = (Get-Item "$env:LOCALAPPDATA\Programs\Python\Python*\python.exe" | Select-Object -First 1).FullName
$env:SDL_VIDEODRIVER='dummy'
$env:SDL_AUDIODRIVER='dummy'
& $pythonExe -m pytest -q
```

2) Apply `changes.patch` (if you want; the files are already present in the workspace)

```powershell
# If you want to apply the provided changes.patch (already reflected in files):
# git apply will modify the working tree; only do this if you previously reverted changes.
if (Test-Path .\changes.patch) { git apply .\changes.patch }
```

3) Create branch, stage and commit (use `COMMIT_MESSAGE.txt`)

```powershell
git checkout -b refactor/logging-resource-manager
git add -A
git commit -F COMMIT_MESSAGE.txt
```

4) Push branch to origin

```powershell
git push -u origin refactor/logging-resource-manager
```

5) Open PR

- Use the content of `PR_DESCRIPTION.md` as the body of the PR; you can also use `.github/PULL_REQUEST_TEMPLATE.md`.
- If your `origin` is a GitHub repo, the PR URL format is:

```
https://github.com/<owner>/<repo>/compare/main...refactor/logging-resource-manager?expand=1
```

6) Alternative: run the helper to do the above (requires `git` installed)

```powershell
# This will attempt to apply patch, commit and push (APPLY_AND_PUSH.ps1 must be present)
powershell -ExecutionPolicy Bypass -File .\APPLY_AND_PUSH.ps1

# If Git is not installed, use the auto-installer helper which downloads the Git installer
# and then runs the apply/push helper (it will prompt you to run the Git installer interactively):
powershell -ExecutionPolicy Bypass -File .\AUTO_INSTALL_AND_PUSH.ps1
```

7) If you prefer a ZIP of the modified files (to upload somewhere or keep an offline copy)

```powershell
# Package current workspace into a zip (exclude virtual envs if present)
Compress-Archive -Path * -DestinationPath ..\CONVIVIO-changes.zip -Force
```

8) Notes & troubleshooting

- If `git` is not found, install Git for Windows (https://git-scm.com/download/win) and re-open PowerShell.
- If `git push` fails due to authentication, configure your credentials (SSH or GitHub CLI) or use the GitHub UI to create a PR from the branch once pushed.
- All tests passed locally at script creation time; re-run tests before opening the PR to confirm no local changes broke things.

Files of interest (already in the repo root):
- `COMMIT_MESSAGE.txt` — prepared commit message
- `PR_DESCRIPTION.md` — PR body draft
- `changes.patch` — summary patch bundle
- `APPLY_AND_PUSH.ps1` / `AUTO_INSTALL_AND_PUSH.ps1` — helpers

-- End of checklist
