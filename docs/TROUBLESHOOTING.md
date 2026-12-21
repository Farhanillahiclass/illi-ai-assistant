# ILLI AI Troubleshooting

## Run the startup check

```console
illi-ai --check
```

If it reports an unsupported Python version, install Python 3.10, 3.11, or 3.12 and retry in that environment.

## `illi-ai` or `illi` is not recognized

- Confirm installation with `python -m pip show illi-ai-professional`.
- Reinstall with `python -m pip install --upgrade illi-ai-professional`.
- Launch as a module:

  ```console
  python -m illi_ai
  ```

- On Windows, ensure the active Python environment's `Scripts` directory is on `PATH`.

## Python package installer errors

- Upgrade pip: `python -m pip install --upgrade pip`
- Use a virtual environment to avoid system or PEP 668 restrictions.
- On Windows, install 64-bit Python.
- Record the complete final error and report it through the Installation problem issue form.

## Port 5000 is already in use

Stop the process that currently listens on `127.0.0.1:5000`, then start ILLI again. Do not expose an existing service by changing ILLI's host without authentication.

## Browser does not open

Open <http://127.0.0.1:5000> manually. Confirm that the terminal is still running and has not reported an error.

## Missing dashboard data or invalid configuration

ILLI seeds missing runtime files and uses safe defaults for invalid JSON. Back up and inspect files under `~/.illi` or `ILLI_HOME`. Remove only the damaged JSON file if you want ILLI to recreate it.

## Camera unavailable

- Check OS camera permissions.
- Close Zoom, Teams, or another application using the camera.
- Install the bundled `opencv-python` dependency and restart ILLI.

## PDF upload fails

- Use a text-readable PDF under 25 MB.
- Scanned PDFs require OCR and are not automatically extracted.
- Check that `pypdf` is installed:

  ```console
  python -m pip install --upgrade pypdf
  ```

## Prayer times or research data is unavailable

Check network access and retry. Prayer-time fallback values are illustrative and must not be treated as authoritative.

## Desktop shortcut problems

```console
illi-ai --repair-shortcut
```

If no shortcut is found:

```console
illi-ai --setup-shortcut
```

## Collecting a bug report

Include:

- Operating system and version
- Python version
- ILLI AI version
- Installation method
- Exact steps
- Complete error text
- `illi-ai --check` output

Remove passwords, tokens, API keys, personal names, private paths, and private runtime data before sharing logs.
