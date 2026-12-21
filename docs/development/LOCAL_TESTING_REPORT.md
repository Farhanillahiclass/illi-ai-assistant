# ILLI AI Local Testing Report

## Summary

- Repository status: PASS - release-candidate work prepared for v1.2.8
- Local environment: PASS - Python 3.12.13, Windows, existing project virtual environment
- Test suite: PASS - 21/21 pytest tests
- Package build: PASS - wheel and source distribution built
- Twine validation: PASS - both distribution files
- Fresh wheel install: PASS - base package CLI startup check
- YOLO26n validation: PASS - Ultralytics 8.4.251 loaded `yolo26n.pt` and ran synthetic inference
- Windows shortcut: PASS - creation, repair, removal, and launch test
- Live dashboard: PASS - `/` and `/api/status` returned HTTP 200

## Founder Profile

The CV data was added to the Founder dashboard:

- n8n automation and LLM-agent specialization
- Lahore, Punjab location
- MRS and internship experience
- Education and certifications
- Applied ML, automation, and backend projects

The source-checkout and packaged founder resources now contain the same profile data.

## Vision

The optional `vision` extra installs Ultralytics 8.4.251 and the YOLO26n nano checkpoint is bundled in the wheel.

```console
pip install "illi-ai-professional[vision]"
```

YOLO26n provides object/person detections. OpenCV motion detection and Haar face fallback remain available when YOLO is not installed or camera access fails.

Camera hardware and Windows camera permission are still required for live camera testing.

## Bugs Found and Fixed

1. Existing `.venv` retained editable package metadata for v1.2.6.
   - Fixed by reinstalling the v1.2.7 checkout editable package.
2. Desktop shortcut launch test failed before the editable environment was refreshed.
   - Fixed by environment refresh; launch test now passes.
3. Duplicate PDF filenames could overwrite existing stored files.
   - Fixed by generating `_2`, `_3`, and subsequent unique filenames.
4. PDF uploads had no explicit 20 MB application limit.
   - Fixed with a 20 MB limit and HTTP 413 response.
5. Remote HTTP startup did not require encrypted transport.
   - Fixed by requiring `ILLI_TLS_CERT` and `ILLI_TLS_KEY` for remote mode.
6. YOLO weights were not packaged reliably.
   - Fixed by bundling `yolo26n.pt` in `illi_ai/resources`.

## Security

- Local server binds to `127.0.0.1` by default.
- Debug mode is disabled.
- Remote mode requires a bearer token.
- Remote mode requires TLS certificate and key paths.
- Session cookies are HTTP-only and SameSite=Lax.
- Remote session cookies are secure.
- Upload filenames are sanitized and path-traversal constrained.
- PDF uploads are limited to 20 MB.
- Power actions remain disabled.

## Remaining Limitations

- Live camera capture was not verified unless Windows hardware and permissions are available.
- Remote TLS was validated in code and startup checks, not with a real certificate.
- Windows installer build was not rerun after the final YOLO/profile changes.
- PyPI upload was not performed.
