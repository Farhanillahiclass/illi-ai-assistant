# ILLI AI Implementation Plan

## Existing functionality to preserve

- Flask dashboard and local JSON-backed tasks, habits, goals, health, notes, memory, settings, and briefing data.
- Bundled intent/FAQ knowledge and PDF book indexing.
- Local system monitoring and optional camera/media/application integrations.
- The `illi-ai-professional` PyPI package, `illi-ai` and `illi` commands, and `python -m illi_ai`.
- The current Windows installer, Desktop/Start Menu shortcuts, and release-candidate version `1.2.8`.

## Phase order

1. Inspect baseline behavior and tests, then document verified repository facts.
2. Improve CLI startup checks, configuration recovery, and first-run guidance without changing the local default.
3. Harden the Flask local server, JSON input handling, PDF upload handling, and desktop application launcher.
4. Add issue forms, CI, tests, and test documentation.
5. Add installation, troubleshooting, security, roadmap, and contribution documentation.
6. Run pytest and available package/build checks; report only verified results.

## Verification targets

- Python 3.10-3.12 compatibility is stated accurately.
- The dashboard defaults to `127.0.0.1:5000` and debug mode is disabled.
- Missing data/configuration is seeded or reported safely.
- PDF uploads are limited, filename-safe, and cannot escape the local books directory.
- Unsupported app-launch names are rejected instead of passed to a shell.
- Existing dashboard/API behavior remains covered by regression tests.
