# Security Policy

## Supported versions

The maintained release-candidate code is `1.2.8`. The latest public PyPI release is currently `1.2.6` until the next package is explicitly approved and uploaded.

## Reporting vulnerabilities

Please report suspected vulnerabilities through [GitHub private security advisories](https://github.com/Farhanillahiclass/illi-ai-assistant/security/advisories/new). Do not publish secrets or exploit details in public issues.

Include a clear impact description, reproduction steps, affected version, and suggested remediation. Remove credentials and personal data from logs and screenshots.

## Safe deployment

- The dashboard binds to `127.0.0.1:5000` by default.
- Flask debug mode is disabled.
- Runtime data is stored under `ILLI_HOME` or `~/.illi` and is not encrypted; protect the operating-system account and disk.
- Never commit `.env`, API keys, passwords, tokens, or personal JSON runtime data.
- PDF uploads are limited to 20 MB and filenames are sanitized.
- Optional remote access is disabled unless `ILLI_ALLOW_REMOTE=1` is set and `ILLI_AUTH_TOKEN` provides a bearer token.
- Remote access is intended only for a trusted network and should be protected by a firewall or reverse proxy.
- Local desktop launch actions use an allowlist instead of accepting arbitrary shell commands.

## Network exposure warning

The normal local dashboard is unauthenticated. Do not expose port 5000 directly to the public internet or a shared/untrusted network. Remote mode is explicitly opt-in and requires authentication, but it is not a substitute for OS firewall controls or secure transport.
