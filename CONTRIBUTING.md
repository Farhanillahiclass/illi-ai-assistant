# Contributing to ILLI AI

## Ways to contribute

- Fix reproducible bugs
- Improve tests and documentation
- Improve Windows or cross-platform behavior
- Review security and privacy behavior
- Propose scoped features

Use GitHub Issues for actionable bugs and feature requests. Use GitHub Discussions for open-ended questions and community conversation once Discussions is enabled.

## Fork and clone

```console
git clone https://github.com/<your-user>/illi-ai-assistant.git
cd illi-ai-assistant
git remote add upstream https://github.com/Farhanillahiclass/illi-ai-assistant.git
```

## Development environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
illi-ai --check
```

macOS/Linux:

```console
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
illi-ai --check
```

## Run ILLI and tests

```console
illi-ai
python -m pytest -v
python -m pip check
python -m compileall .
```

Set `ILLI_HOME` to a temporary directory for test or development isolation.

## Create a branch

```console
git switch -c fix/short-description
```

Use names such as `fix/`, `feature/`, `docs/`, or `test/`.

## Code expectations

- Preserve existing behavior and backward compatibility.
- Keep local access as the default.
- Add pytest coverage for bug fixes and new behavior.
- Validate filenames, JSON input, API input, uploads, and environment variables.
- Do not log tokens, secrets, personal notes, or uploaded document contents.
- Update README, CHANGELOG, and relevant docs for user-visible changes.

## Commit conventions

Use concise conventional-style summaries:

```text
fix: prevent PDF filename overwrites
docs: improve Windows installation guide
test: add remote authentication coverage
feat: add optional YOLO vision detection
```

## Submit a pull request

1. Keep the change focused.
2. Run the relevant tests and full suite.
3. Complete the pull request checklist.
4. Link a related issue or explain why no issue exists.
5. Submit against `main`.

Pull requests should not include virtual environments, build outputs, personal runtime data, API keys, credentials, logs, databases, or temporary files.

## Bug reports and feature proposals

- Use the Bug report template for reproducible defects.
- Use the Installation problem template for setup failures.
- Use the Feature request template for scoped product ideas.
- Discuss broad or uncertain ideas before a large implementation.
- Never place credentials or sensitive logs in public issues.

## Security

Report vulnerabilities privately through the repository's GitHub Security Advisory process. Do not create public exploit details or public security issues.
