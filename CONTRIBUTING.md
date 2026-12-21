# Contributing to ILLI AI

## Ways to contribute

Thanks for helping improve ILLI AI! Contributions can include bug fixes, tests, documentation, accessibility, Windows support, or focused feature work.

## Before you start

- For questions, ideas, and early feedback, use [GitHub Discussions](https://github.com/Farhanillahiclass/illi-ai-assistant/discussions).
- For a reproducible defect or installation problem, [open an issue](https://github.com/Farhanillahiclass/illi-ai-assistant/issues) and include steps to reproduce it.
- For an actionable feature proposal, [open an issue](https://github.com/Farhanillahiclass/illi-ai-assistant/issues) describing the problem and expected outcome.
- For help preparing a change, see [Support](.github/SUPPORT.md).

Please check existing discussions and issues first. Never include API keys, passwords, authentication tokens, private notes, personal data, or sensitive logs in public posts.

## Fork and clone

1. Open the [ILLI AI repository](https://github.com/Farhanillahiclass/illi-ai-assistant) and select **Fork**.
2. Clone your fork, replacing `<YOUR-USERNAME>` with your GitHub username:

   ```powershell
   git clone https://github.com/<YOUR-USERNAME>/illi-ai-assistant.git
   cd illi-ai-assistant
   git remote add upstream https://github.com/Farhanillahiclass/illi-ai-assistant.git
   ```

3. Create a branch for your change:

   ```powershell
   git fetch upstream
   git switch -c fix/short-description upstream/main
   ```

Use a descriptive prefix such as `fix/`, `feature/`, `docs/`, or `test/`.

## Set up on Windows

Open PowerShell in the cloned project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
illi-ai --check
```

If PowerShell blocks environment activation, you can leave it inactive and call the virtual environment directly:

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\illi-ai.exe --check
```

## Set up on macOS or Linux

```console
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
illi-ai --check
```

## Run the application and tests

With the virtual environment active, start ILLI AI with:

```console
illi-ai
```

The local dashboard opens at <http://127.0.0.1:5000>. Stop it with `Ctrl+C`.

Run the test and basic quality checks from the project folder:

```powershell
$env:ILLI_NO_BROWSER = "1"
$env:ILLI_HOME = Join-Path $env:TEMP "illi-contributor-tests"
python -m pytest -v
python -m pip check
python -m compileall .
```

`ILLI_HOME` keeps test runtime data separate from your personal ILLI data. Use the equivalent `export ILLI_NO_BROWSER=1` and `export ILLI_HOME=...` commands in macOS/Linux shells.

## Open a pull request

1. Keep the change focused and preserve existing behavior.
2. Add or update tests for behavior you change.
3. Run the relevant tests and checks above.
4. Commit your changes and push the branch to your fork:

   ```powershell
   git add <changed-files>
   git commit -m "fix: describe the change"
   git push -u origin fix/short-description
   ```

5. On GitHub, open a pull request from your fork's branch into `Farhanillahiclass/illi-ai-assistant:main`.
6. Describe the problem, your solution, how you tested it, and link a related issue when available.

Pull requests must not include virtual environments, build outputs, personal runtime data, API keys, credentials, logs, databases, or temporary files.

## Code and commit conventions

- Keep local access as the default and preserve backward compatibility.
- Validate filenames, JSON/API input, uploads, and environment variables.
- Never log tokens, secrets, personal notes, or uploaded document contents.
- Update the README, changelog, and relevant documentation for user-visible changes.
- Use concise commit summaries such as `fix: prevent PDF filename overwrites`, `docs: improve Windows setup`, or `test: cover remote authentication`.

## Security

Report vulnerabilities privately through the repository's [GitHub Security Advisory process](https://github.com/Farhanillahiclass/illi-ai-assistant/security/advisories/new). Do not publish exploit details in an issue or discussion.
