# Contributing to ILLI

## Before you start

- Use Python 3.10, 3.11, or 3.12.
- Preserve existing functionality and package name `illi-ai-professional`.
- Never commit runtime data, API keys, passwords, tokens, or personal files.
- Use issue templates for bugs, installation problems, feature requests, and improvements.

## Development setup

See [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) for Windows, macOS, and Linux commands.

```console
python -m venv .venv
# Activate .venv using the platform-specific command
python -m pip install -e ".[test]"
python -m pytest -q
```

## Change expectations

- Add or update pytest coverage for behavior changes.
- Keep Flask endpoints local by default.
- Validate external input and reject unsafe file names or process arguments.
- Update README, relevant docs, and CHANGELOG entries for user-visible changes.
- Run `illi-ai --check` and the focused tests before opening a pull request.

## Reporting

- Bug reports: use the Bug report form.
- Installation failures: use the Installation problem form.
- Security vulnerabilities: use the private security-advisory process, not a public issue.
