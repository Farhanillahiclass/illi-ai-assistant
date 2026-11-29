# ILLI AI — Local Personal Assistant

**A privacy-conscious, locally hosted personal assistant by Muhammad Farhan.**

ILLI combines a web dashboard with a Python/Flask backend for personal productivity, system awareness, knowledge tools, and selected desktop actions.

<p align="center">
  <strong>Local-first · Python · Flask · JavaScript · OpenCV</strong>
</p>

## Overview

ILLI is designed to run on your own computer. Its dashboard provides a single place to interact with supported assistant features while the Python backend handles local data and system integrations.

### Capabilities

| Area | What is included |
|---|---|
| Dashboard | Browser-based control panel and live status |
| Assistant chat | Command and intent handling through the local backend |
| Productivity | Tasks, habits, goals, notes, and focus timer |
| System monitor | CPU, memory, disk, battery, and process information (when supported) |
| Vision | Optional webcam-based face detection using OpenCV |
| Media | Supported operating-system media controls |
| Personal memory | Local JSON-backed preferences and notes |
| Islamic tools | Prayer-time panel, reminders, and knowledge content |
| Knowledge | Local PDF text extraction and searchable knowledge indexes |

> **Feature availability:** Some capabilities depend on your operating system, permissions, installed optional packages, camera hardware, and network availability. Prayer-time retrieval can use the AlAdhan online service; offline fallback times are placeholders and should not be treated as accurate prayer times.

## Screenshots

Add current screenshots to `docs/screenshots/` and link them here when ready. No placeholder screenshots are presented as real product captures.

## Requirements

- Windows, macOS, or Linux
- Python 3.10 or newer recommended
- pip
- Optional: a working webcam for Vision
- Optional: OS-specific media-control support

## Quick start

### Install from PyPI

After the 1.0.0 release is published:

```bat
python -m pip install illi-ai-professional
illi
```

Then open **http://127.0.0.1:5000**.

### Windows (PowerShell or Git Bash)

```bash
cd Illi_System
python -m venv .venv
source .venv/Scripts/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

If using Windows Command Prompt, activate with:

```bat
.venv\Scripts\activate
```

### macOS / Linux

```bash
cd Illi_System
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

## Optional: repair OpenCV on Windows

If OpenCV fails to import, close applications using the camera and run:

```bash
python -m pip install --force-reinstall "numpy<2" "opencv-python>=4.8,<4.10"
```

Then restart ILLI.

## Local data and privacy

- Runtime data is stored in the local `memory/` and `data/` folders.
- Personal chat history, health entries, notes, and uploaded documents are intentionally excluded from this public source package.
- Do not commit personal records, API keys, credentials, private documents, or local environment folders.
- The dashboard uses externally hosted font/icon assets when an internet connection is available.
- The Flask server is configured to bind to `127.0.0.1`; do not expose it to a public network without adding authentication and a security review.

## Project structure

```text
Illi_System/
├── app.py
├── main.py
├── config/
│   └── settings.json
├── core/
│   └── illi_core.py
├── dashboard/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── modules/
│   ├── islamic_tools.py
│   ├── system_monitor.py
│   └── task_manager.py
├── memory/
│   ├── founder.json
│   ├── knowledge/
│   └── training/
├── scripts/
└── requirements.txt
```

## Training data

The included intent/FAQ dataset is a lightweight local intent and response resource, not a foundation-model fine-tune.

```bash
python scripts/train_illi.py
```

This regenerates the local training index. Review dataset contents and licensing before adding external material.

## API

The Flask backend exposes local endpoints for dashboard data and supported actions. See the route definitions in `app.py` for the current implementation. The API is intended for local use and is not an authenticated public service.

## Known limitations

- ILLI is not a general-purpose, ChatGPT-equivalent language model.
- Some commands rely on operating-system-specific integrations.
- Webcam features require a compatible camera and user permission.
- Prayer times require a configured city and a reliable source; fallback values are illustrative only.
- No claim of guaranteed accuracy, uninterrupted operation, or production-grade security is made.

## Contributing

Issues and pull requests are welcome. Please include:
1. A clear description of the problem or proposed change.
2. Steps to reproduce bugs.
3. Operating system and Python version.
4. Relevant logs with personal information and secrets removed.

## Author

**Muhammad Farhan**

- [GitHub](https://github.com/Farhanillahiclass)
- [LinkedIn](https://www.linkedin.com/in/muhammadfarhanmrs)
- [YouTube](https://www.youtube.com/@FarhanMRSDeveloper)
- [MRS](https://mrsplatform.tech)

---

*Built with a local-first mindset.*
