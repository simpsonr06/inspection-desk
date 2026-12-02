# Development Setup

## Verified host environment

- OS: Windows 11 Home, 64-bit
- CPU: AMD Ryzen 5 6600H, 6 cores / 12 logical processors
- Physical RAM: approximately 7.19 GB available/total as reported during environment inspection
- Workspace: `E:\Projects\Inspection Desk`
- Python: 3.11.9
- Node.js: v26.14.0
- npm: 11.21.3 (verified using `npm.cmd`)
- Git: 2.56.1.windows.1
- GitHub CLI: 2.106.0
- GitHub account authenticated through `gh`

## Repository

- GitHub: `https://github.com/simpsonr06/inspection-desk`
- Visibility: private
- Local branch: `main`
- Remote: `origin` using HTTPS

## PowerShell npm note

PowerShell currently blocks `npm.ps1` under the machine's script execution policy. `npm.cmd --version` succeeds. Use `npm.cmd` for npm commands in PowerShell. Do not weaken execution policy merely to work around this.

## Deferred

Docker Desktop and WSL2 are intentionally deferred because of the constrained RAM budget. No framework dependencies, PostgreSQL server, dataset, or ML packages are required during Phase 0.

## Verification commands

```powershell
python --version
py -3.11 --version
node --version
npm.cmd --version
git --version
gh --version
gh auth status
git branch --show-current
git remote -v
gh repo view simpsonr06/inspection-desk --json nameWithOwner,isPrivate,url,defaultBranchRef
```

Do not put access tokens, passwords, or other secrets in this file.
