#!/usr/bin/env python3
"""
ILLI AI v1.2.7 — Local Personal Assistant
Created by Muhammad Farhan

All major features implemented for local use.
Run:  python app.py
Open: http://127.0.0.1:5000
"""

from flask import Flask, jsonify, request, send_from_directory, session
from pathlib import Path
from datetime import datetime, timedelta
import json
import os
import platform
import subprocess
import webbrowser
import shutil
import threading
import time
import logging
import hmac
import secrets
from werkzeug.utils import secure_filename

# ── Optional dependencies ────────────────────
try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False

try:
    import cv2
    _ = getattr(cv2, "VideoCapture", None)
    HAS_CV2 = _ is not None
except Exception:
    HAS_CV2 = False
    cv2 = None

try:
    from pypdf import PdfReader
    HAS_PYPDF = True
except ImportError:
    try:
        from PyPDF2 import PdfReader
        HAS_PYPDF = True
    except ImportError:
        HAS_PYPDF = False

try:
    import importlib.util
    HAS_YOLO = importlib.util.find_spec("ultralytics") is not None
except Exception:
    HAS_YOLO = False

PACKAGE_DIR = Path(__file__).resolve().parent
RESOURCE_DIR = PACKAGE_DIR / "resources"
BASE = Path(os.environ.get("ILLI_HOME", Path.home() / ".illi")).expanduser()
MEMORY = BASE / "memory"
DATA = BASE / "data"
DASHBOARD = PACKAGE_DIR / "dashboard"
KNOWLEDGE_DIR = MEMORY / "knowledge"
BOOKS_DIR = MEMORY / "books"
BASE.mkdir(parents=True, exist_ok=True)
MEMORY.mkdir(exist_ok=True)
DATA.mkdir(exist_ok=True)
KNOWLEDGE_DIR.mkdir(exist_ok=True)
BOOKS_DIR.mkdir(exist_ok=True)

app = Flask(__name__, static_folder=str(DASHBOARD), static_url_path="")
app.config.update(
    MAX_CONTENT_LENGTH=25 * 1024 * 1024,
    JSON_SORT_KEYS=False,
    SECRET_KEY=os.environ.get("ILLI_AUTH_TOKEN") or secrets.token_hex(32),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("ILLI_ALLOW_REMOTE") == "1",
)
app.logger.setLevel(logging.INFO)


@app.before_request
def enforce_optional_remote_auth():
    if os.environ.get("ILLI_ALLOW_REMOTE") != "1":
        return None
    expected = os.environ.get("ILLI_AUTH_TOKEN")
    if not expected:
        return jsonify({"error": "Remote access is disabled until ILLI_AUTH_TOKEN is configured."}), 403
    if request.endpoint == "api_auth_login":
        return None
    if not request.path.startswith("/api/"):
        return None
    if session.get("illi_authenticated") is True:
        return None
    supplied = request.headers.get("Authorization", "")
    if not hmac.compare_digest(supplied.encode("utf-8"), f"Bearer {expected}".encode("utf-8")):
        return jsonify({"error": "Authentication required."}), 401
    return None


@app.errorhandler(413)
def request_too_large(_error):
    return jsonify({"error": "Upload exceeds the 25 MB limit."}), 413


@app.errorhandler(400)
def bad_request(_error):
    return jsonify({"error": "Invalid request format."}), 400

# ══════════════════════════════════════════════
#  Helpers
# ══════════════════════════════════════════════

def load_json(path, default=None):
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError) as exc:
            app.logger.warning("Could not read %s: %s. Using safe defaults.", path.name, exc)
    return default if default is not None else {}

def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def now_iso():
    return datetime.now().isoformat()

# ══════════════════════════════════════════════
#  Files
# ══════════════════════════════════════════════

F_MEMORY   = MEMORY / "user_memory.json"
F_TASKS    = MEMORY / "tasks.json"
F_HABITS   = MEMORY / "habits.json"
F_HEALTH   = MEMORY / "health.json"
F_GOALS    = MEMORY / "goals.json"
F_NOTES    = MEMORY / "notes.json"
F_SETTINGS = MEMORY / "settings.json"

# Seed defaults
if not F_TASKS.exists():
    save_json(F_TASKS, [
        {"id": 1, "title": "Complete project documentation", "priority": "high", "completed": False, "created_at": now_iso()},
        {"id": 2, "title": "Review weekly goals", "priority": "medium", "completed": False, "created_at": now_iso()},
        {"id": 3, "title": "Fajr ke baad gym", "priority": "habit", "completed": False, "created_at": now_iso()},
    ])

if not F_HABITS.exists():
    save_json(F_HABITS, [
        {"id": 1, "name": "Fajr Salah", "streak": 0, "last_done": None, "target": "daily"},
        {"id": 2, "name": "Gym / Workout", "streak": 0, "last_done": None, "target": "daily"},
        {"id": 3, "name": "Quran 1 page", "streak": 0, "last_done": None, "target": "daily"},
        {"id": 4, "name": "Drink 8 glasses water", "streak": 0, "last_done": None, "target": "daily"},
    ])

if not F_HEALTH.exists():
    save_json(F_HEALTH, {
        "water_glasses": 0, "calories": 0, "protein": 0, "carbs": 0, "fat": 0,
        "sleep_hours": 0, "workout": False, "mood": "neutral",
        "weight_kg": None, "steps": 0, "last_updated": None
    })

if not F_GOALS.exists():
    save_json(F_GOALS, [])

if not F_NOTES.exists():
    save_json(F_NOTES, [])

if not F_MEMORY.exists():
    save_json(F_MEMORY, {
        "user_name": "", "city": "Lahore", "occupation": "",
        "preferences": {"language": "roman_urdu", "greeting_style": "islamic"},
        "strengths": [], "challenges": [], "family": [], "notes": [],
        "created_at": now_iso()
    })

if not F_SETTINGS.exists():
    save_json(F_SETTINGS, {
        "theme": "dark", "city": "Lahore", "country": "Pakistan",
        "islamic_mode": True, "focus_minutes": 25, "water_goal": 8
    })

# ══════════════════════════════════════════════
#  Islamic Tools — Live Salah times (Aladhan)
# ══════════════════════════════════════════════

_FALLBACK_SALAH = {
    "Fajr": "05:12", "Dhuhr": "12:18", "Asr": "15:45",
    "Maghrib": "18:22", "Isha": "19:45"
}
_salah_cache = {"date": None, "city": None, "times": dict(_FALLBACK_SALAH), "source": "fallback"}

REMINDERS = [
    "Remember Allah in all conditions — Alhamdulillah.",
    "Guard your Salah — it is the coolness of the eyes.",
    "A good deed is never lost with Allah.",
    "Seek knowledge from the cradle to the grave.",
    "The best among you are those who have the best manners.",
    "Indeed, with hardship comes ease. (94:6)",
    "And He found you lost and guided [you]. (93:7)",
]

def greeting():
    h = datetime.now().hour
    if 5 <= h < 12: return "Assalam o Alaikum — Subah Bakhair"
    if 12 <= h < 17: return "Assalam o Alaikum — Good Afternoon"
    if 17 <= h < 20: return "Assalam o Alaikum — Sham Bakhair"
    return "Assalam o Alaikum — Good Night"

def get_salah_times(force=False):
    """Live prayer times via Aladhan API. Cached per day. Fallback if offline."""
    settings = load_json(F_SETTINGS)
    city = settings.get("city") or "Lahore"
    country = settings.get("country") or "Pakistan"
    today = datetime.now().strftime("%Y-%m-%d")
    if (not force and _salah_cache["date"] == today and _salah_cache["city"] == city
            and _salah_cache.get("source") == "aladhan"):
        return dict(_salah_cache["times"]), city, "aladhan"
    times = dict(_FALLBACK_SALAH)
    source = "fallback"
    try:
        import urllib.request
        import urllib.parse
        q = urllib.parse.urlencode({"city": city, "country": country, "method": 1})
        url = "https://api.aladhan.com/v1/timingsByCity?" + q
        req = urllib.request.Request(url, headers={"User-Agent": "Illi/1.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        t = data.get("data", {}).get("timings", {})
        mapping = {}
        for name in ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]:
            val = (t.get(name) or "").split()[0] if t.get(name) else None
            if val and ":" in val:
                mapping[name] = val[:5]
        if len(mapping) == 5:
            times = mapping
            source = "aladhan"
    except Exception as e:
        source = "fallback"
    _salah_cache.update({"date": today, "city": city, "times": times, "source": source})
    return dict(times), city, source

def next_salah():
    times, city, source = get_salah_times()
    now = datetime.now()
    cur = now.strftime("%H:%M")
    for name in ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]:
        tm = times.get(name, "00:00")
        if tm > cur:
            hh, mm = map(int, tm.split(":")[:2])
            target = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
            mins = int((target - now).total_seconds() // 60)
            return {"next": name, "time": tm, "minutes_left": mins, "city": city, "source": source}
    tm = times.get("Fajr", "05:00")
    hh, mm = map(int, tm.split(":")[:2])
    target = (now + timedelta(days=1)).replace(hour=hh, minute=mm, second=0, microsecond=0)
    mins = int((target - now).total_seconds() // 60)
    return {"next": "Fajr", "time": tm, "minutes_left": mins, "city": city, "source": source}

# ══════════════════════════════════════════════
#  System Monitor + Control
# ══════════════════════════════════════════════

def system_status():
    if not HAS_PSUTIL:
        return {"available": False, "cpu": 0, "ram": {}, "disk": {}, "battery": {}}
    cpu = psutil.cpu_percent(interval=0.2)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    try:
        bat = psutil.sensors_battery()
    except (AttributeError, OSError):
        bat = None
    battery = {"percent": None, "plugged": None}
    if bat:
        battery = {"percent": bat.percent, "plugged": bat.power_plugged}
    net = {}
    try:
        n = psutil.net_io_counters()
        net = {"sent_mb": round(n.bytes_sent / 1e6, 1), "recv_mb": round(n.bytes_recv / 1e6, 1)}
    except Exception:
        pass
    return {
        "available": True,
        "cpu": round(cpu, 1),
        "ram": {"percent": mem.percent, "used_gb": round(mem.used/1e9, 2), "total_gb": round(mem.total/1e9, 2)},
        "disk": {"percent": disk.percent, "used_gb": round(disk.used/1e9, 2), "total_gb": round(disk.total/1e9, 2)},
        "battery": battery,
        "network": net,
        "platform": platform.system(),
        "boot_time": datetime.fromtimestamp(psutil.boot_time()).isoformat() if hasattr(psutil, "boot_time") else None
    }

def list_processes(limit=15):
    if not HAS_PSUTIL:
        return []
    procs = []
    for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
        try:
            info = p.info
            procs.append(info)
        except Exception:
            pass
    procs.sort(key=lambda x: x.get("cpu_percent") or 0, reverse=True)
    return procs[:limit]

# ══════════════════════════════════════════════
#  Vision (OpenCV) — works when camera available
# ══════════════════════════════════════════════

_vision_state = {
    "motion": False, "faces": 0, "running": False,
    "last_check": None, "motion_events": 0, "error": None, "available": False,
    "model": "YOLO26n" if HAS_YOLO else "OpenCV Haar",
    "detections": []
}
_vision_lock = threading.Lock()
_vision_stop = threading.Event()
_vision_thread = None
_yolo_model = None

def _get_yolo_model():
    global _yolo_model
    if _yolo_model is not None:
        return _yolo_model
    if not HAS_YOLO:
        return None
    try:
        from ultralytics import YOLO
        bundled = Path(__file__).resolve().parent / "resources" / "yolo26n.pt"
        weights = bundled if bundled.is_file() else "yolo26n.pt"
        _yolo_model = YOLO(str(weights))
        return _yolo_model
    except Exception as exc:
        with _vision_lock:
            _vision_state["error"] = f"YOLO26 unavailable: {exc}"
        return None

def _detect_objects(frame):
    model = _get_yolo_model()
    if model is None:
        return [], "Haar/OpenCV"
    try:
        result = model.predict(frame, imgsz=320, conf=0.35, verbose=False)[0]
        names = getattr(result, "names", {}) or {}
        detections = []
        for box in getattr(result, "boxes", []) or []:
            cls_id = int(box.cls.item())
            confidence = float(box.conf.item())
            x1, y1, x2, y2 = [float(v) for v in box.xyxy[0].tolist()]
            detections.append({
                "class": names.get(cls_id, str(cls_id)),
                "confidence": round(confidence, 3),
                "box": [round(x1, 1), round(y1, 1), round(x2, 1), round(y2, 1)]
            })
        return detections, "YOLO26n"
    except Exception as exc:
        with _vision_lock:
            _vision_state["error"] = f"YOLO26 inference failed: {exc}"
        return [], "Haar/OpenCV"

def _get_cascade():
    if not HAS_CV2 or not hasattr(cv2, "CascadeClassifier"):
        return None
    paths = []
    if hasattr(cv2, "data") and hasattr(cv2.data, "haarcascades"):
        paths.append(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    paths += [
        "/usr/share/opencv4/haarcascades/haarcascade_frontalface_default.xml",
        "/usr/local/share/opencv4/haarcascades/haarcascade_frontalface_default.xml",
    ]
    for pth in paths:
        if pth and os.path.exists(pth):
            c = cv2.CascadeClassifier(pth)
            if not c.empty():
                return c
    return None

def open_camera():
    """Windows-safe camera open. Tries DirectShow first (fixes MSMF grabFrame errors)."""
    if not HAS_CV2:
        return None
    backends = []
    if platform.system() == "Windows":
        # CAP_DSHOW avoids MSMF error -1072873821
        if hasattr(cv2, "CAP_DSHOW"):
            backends.append(cv2.CAP_DSHOW)
        if hasattr(cv2, "CAP_MSMF"):
            backends.append(cv2.CAP_MSMF)
    backends.append(None)  # default
    for idx in (0, 1):
        for be in backends:
            try:
                cap = cv2.VideoCapture(idx, be) if be is not None else cv2.VideoCapture(idx)
                if not cap.isOpened():
                    cap.release()
                    continue
                # warm-up reads
                ok = False
                for _ in range(8):
                    ret, frame = cap.read()
                    if ret and frame is not None:
                        ok = True
                        break
                    time.sleep(0.05)
                if ok:
                    return cap
                cap.release()
            except Exception:
                try:
                    cap.release()
                except Exception:
                    pass
    return None

def vision_snapshot():
    """Single-frame face detection."""
    if not HAS_CV2:
        return {"available": False, "error": "OpenCV load fail. Fix: pip install \"numpy<2\" opencv-python==4.8.1.78 — ya Browser Cam use karein"}
    try:
        if not hasattr(cv2, "VideoCapture"):
            return {"available": False, "error": "OpenCV incomplete"}
        cap = open_camera()
        if cap is None:
            return {"available": False, "error": "Camera open fail (MSMF/DSHOW). Close Zoom/Teams using camera, then try Browser Cam button."}
        ret, frame = cap.read()
        cap.release()
        if not ret or frame is None:
            return {"available": False, "error": "Could not read frame"}
        detections, model_name = _detect_objects(frame)
        faces = sum(1 for item in detections if item["class"] == "person")
        if not detections:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            cascade = _get_cascade()
            if cascade is not None:
                faces = len(cascade.detectMultiScale(gray, 1.1, 5, minSize=(30, 30)))
        with _vision_lock:
            _vision_state["faces"] = faces
            _vision_state["detections"] = detections
            _vision_state["model"] = model_name
            _vision_state["last_check"] = now_iso()
            _vision_state["available"] = True
            _vision_state["error"] = None
        return {
            "available": True,
            "faces_detected": faces,
            "detections": detections,
            "model": model_name,
            "frame_shape": list(frame.shape),
            "timestamp": now_iso()
        }
    except Exception as e:
        return {"available": False, "error": str(e)}

def _motion_loop():
    """Background motion detection using frame differencing (no cascade needed)."""
    if not HAS_CV2:
        with _vision_lock:
            _vision_state["error"] = "OpenCV not loaded. Fix: pip install \"numpy<2\" opencv-python==4.8.1.78 then restart app.py"
            _vision_state["running"] = False
        return
    try:
        cap = open_camera()
        if cap is None:
            with _vision_lock:
                _vision_state["error"] = "Camera fail — Zoom/Teams band karein ya Browser Cam use karein"
                _vision_state["running"] = False
            return
        ret, prev = cap.read()
        if not ret or prev is None:
            cap.release()
            with _vision_lock:
                _vision_state["error"] = "Cannot read camera frame"
                _vision_state["running"] = False
            return
        prev_gray = cv2.cvtColor(prev, cv2.COLOR_BGR2GRAY)
        prev_gray = cv2.GaussianBlur(prev_gray, (21, 21), 0)
        cascade = _get_cascade()
        with _vision_lock:
            _vision_state["running"] = True
            _vision_state["available"] = True
            _vision_state["error"] = None
        frame_index = 0
        while not _vision_stop.is_set():
            ret, frame = cap.read()
            if not ret:
                time.sleep(0.3)
                continue
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray = cv2.GaussianBlur(gray, (21, 21), 0)
            diff = cv2.absdiff(prev_gray, gray)
            thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)[1]
            thresh = cv2.dilate(thresh, None, iterations=2)
            motion_pixels = cv2.countNonZero(thresh)
            motion = motion_pixels > 5000  # sensitivity threshold
            faces = 0
            detections = []
            model_name = "YOLO26n" if HAS_YOLO else "OpenCV Haar"
            if motion and HAS_YOLO and frame_index % 10 == 0:
                detections, model_name = _detect_objects(frame)
                faces = sum(1 for item in detections if item["class"] == "person")
            elif cascade is not None and motion:
                faces = len(cascade.detectMultiScale(gray, 1.2, 5, minSize=(40, 40)))
                model_name = "OpenCV Haar"
            with _vision_lock:
                if motion and not _vision_state["motion"]:
                    _vision_state["motion_events"] = _vision_state.get("motion_events", 0) + 1
                _vision_state["motion"] = bool(motion)
                _vision_state["faces"] = faces
                _vision_state["detections"] = detections
                _vision_state["model"] = model_name
                _vision_state["last_check"] = now_iso()
            prev_gray = gray
            frame_index += 1
            time.sleep(0.15)
        cap.release()
    except Exception as e:
        with _vision_lock:
            _vision_state["error"] = str(e)
    finally:
        with _vision_lock:
            _vision_state["running"] = False

def vision_start_motion():
    global _vision_thread
    if _vision_state.get("running"):
        return {"ok": True, "msg": "Already running"}
    _vision_stop.clear()
    _vision_thread = threading.Thread(target=_motion_loop, daemon=True)
    _vision_thread.start()
    return {"ok": True, "msg": "Motion detection started"}

def vision_stop_motion():
    _vision_stop.set()
    return {"ok": True, "msg": "Motion detection stopping"}

# ══════════════════════════════════════════════
#  Media / YouTube Control
# ══════════════════════════════════════════════

def media_action(action: str):
    """Cross-platform media keys. Tries multiple methods."""
    system = platform.system()
    try:
        if system == "Linux":
            mapping = {
                "play_pause": ["xdotool", "key", "XF86AudioPlay"],
                "next": ["xdotool", "key", "XF86AudioNext"],
                "prev": ["xdotool", "key", "XF86AudioPrev"],
                "volume_up": ["xdotool", "key", "XF86AudioRaiseVolume"],
                "volume_down": ["xdotool", "key", "XF86AudioLowerVolume"],
                "mute": ["xdotool", "key", "XF86AudioMute"],
            }
            cmd = mapping.get(action)
            if cmd:
                r = subprocess.run(cmd, check=False, capture_output=True)
                if r.returncode == 0:
                    return {"ok": True, "action": action, "method": "xdotool"}
                # fallback playerctl
                pc = {"play_pause": "play-pause", "next": "next", "prev": "previous",
                      "volume_up": "volume 0.05+", "volume_down": "volume 0.05-", "mute": "volume 0"}.get(action)
                if pc:
                    subprocess.run(["playerctl"] + pc.split(), check=False, capture_output=True)
                    return {"ok": True, "action": action, "method": "playerctl"}
        elif system == "Darwin":
            mapping = {
                "play_pause": 'tell application "System Events" to key code 16',
                "volume_up": "set volume output volume (output volume of (get volume settings) + 10)",
                "volume_down": "set volume output volume (output volume of (get volume settings) - 10)",
                "mute": "set volume output volume 0",
            }
            script = mapping.get(action)
            if script:
                subprocess.run(["osascript", "-e", script], check=False, capture_output=True)
                return {"ok": True, "action": action, "method": "osascript"}
        elif system == "Windows":
            # Virtual key codes via PowerShell
            vk = {"play_pause": 179, "next": 176, "prev": 177, "volume_up": 175, "volume_down": 174, "mute": 173}
            code = vk.get(action)
            if code:
                ps = f"(New-Object -ComObject WScript.Shell).SendKeys([char]{code})"
                # better: use keybd_event style via python if available
                try:
                    import ctypes
                    ctypes.windll.user32.keybd_event(code, 0, 0, 0)
                    ctypes.windll.user32.keybd_event(code, 0, 2, 0)
                    return {"ok": True, "action": action, "method": "ctypes"}
                except Exception:
                    subprocess.run(["powershell", "-Command", ps], check=False, capture_output=True)
                    return {"ok": True, "action": action, "method": "powershell"}
        return {"ok": False, "msg": f"Could not send media key on {system}. Install xdotool (Linux) or focus media player."}
    except Exception as e:
        return {"ok": False, "error": str(e)}

# Salah reminder tracking
_salah_reminded = set()  # "YYYY-MM-DD-Fajr" etc.

# ══════════════════════════════════════════════
#  Routes — Static
# ══════════════════════════════════════════════

@app.route("/")
def index():
    return send_from_directory(DASHBOARD, "index.html")

@app.route("/<path:path>")
def static_proxy(path):
    return send_from_directory(DASHBOARD, path)

# ══════════════════════════════════════════════
#  API — Core
# ══════════════════════════════════════════════

@app.route("/api/auth/login", methods=["POST"])
def api_auth_login():
    if os.environ.get("ILLI_ALLOW_REMOTE") != "1":
        return jsonify({"ok": True, "mode": "local"})
    expected = os.environ.get("ILLI_AUTH_TOKEN")
    data = request.get_json(silent=True) or {}
    supplied = data.get("token") or request.headers.get("Authorization", "").removeprefix("Bearer ").strip()
    if not expected or not hmac.compare_digest(str(supplied).encode("utf-8"), expected.encode("utf-8")):
        return jsonify({"error": "Invalid authentication token."}), 401
    session.clear()
    session["illi_authenticated"] = True
    return jsonify({"ok": True, "mode": "remote"})


@app.route("/api/status")
def api_status():
    mem = load_json(F_MEMORY)
    tasks = load_json(F_TASKS, [])
    return jsonify({
        "name": "ILLI AI", "version": "1.2.7", "creator": "Muhammad Farhan",
        "status": "online", "mode": "fully local",
        "user_name": mem.get("user_name") or "Farhan",
        "greeting": greeting(),
        "pending_tasks": len([t for t in tasks if not t.get("completed")]),
        "psutil": HAS_PSUTIL, "opencv": HAS_CV2,
        "timestamp": now_iso()
    })

@app.route("/api/stats")
def api_stats():
    tasks = load_json(F_TASKS, [])
    habits = load_json(F_HABITS, [])
    health = load_json(F_HEALTH)
    pending = [t for t in tasks if not t.get("completed")]
    completed = [t for t in tasks if t.get("completed")]
    settings = load_json(F_SETTINGS)
    return jsonify({
        "greeting": greeting(),
        "tasks_pending": len(pending),
        "tasks_completed": len(completed),
        "habits_count": len(habits),
        "streak": max([h.get("streak", 0) for h in habits] or [0]),
        "water": health.get("water_glasses", 0),
        "water_goal": settings.get("water_goal", 8),
        "workout": health.get("workout", False),
        "system": system_status(),
        "salah": {"times": get_salah_times()[0], "next": next_salah(), "source": get_salah_times()[2]},
        "reminder": REMINDERS[datetime.now().day % len(REMINDERS)],
        "city": settings.get("city", "Karachi")
    })

# ── System ───────────────────────────────────
@app.route("/api/system")
def api_system():
    return jsonify(system_status())

@app.route("/api/system/processes")
def api_processes():
    return jsonify(list_processes())

@app.route("/api/system/action", methods=["POST"])
def api_system_action():
    """Safe system actions with confirmation flag."""
    data = request.get_json() or {}
    action = data.get("action")
    confirm = data.get("confirm", False)
    if action in ("shutdown", "restart") and not confirm:
        return jsonify({"ok": False, "msg": "Confirmation required. Send confirm:true"}), 400
    # We deliberately do NOT execute real shutdown in this sandbox.
    # On user's machine they can uncomment the subprocess calls.
    return jsonify({
        "ok": True,
        "action": action,
        "msg": f"Action '{action}' received. On real machine, wire to os/shutdown commands with confirmation."
    })

# ── Tasks ────────────────────────────────────
@app.route("/api/tasks", methods=["GET"])
def api_tasks_get():
    return jsonify(load_json(F_TASKS, []))

@app.route("/api/tasks", methods=["POST"])
def api_tasks_add():
    data = request.get_json() or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify({"error": "title required"}), 400
    tasks = load_json(F_TASKS, [])
    new_id = max([t.get("id", 0) for t in tasks] or [0]) + 1
    task = {
        "id": new_id, "title": title,
        "priority": data.get("priority", "medium"),
        "due": data.get("due"), "completed": False,
        "created_at": now_iso()
    }
    tasks.append(task)
    save_json(F_TASKS, tasks)
    return jsonify(task), 201

@app.route("/api/tasks/<int:tid>/complete", methods=["POST"])
def api_task_complete(tid):
    tasks = load_json(F_TASKS, [])
    for t in tasks:
        if t.get("id") == tid:
            t["completed"] = True
            t["completed_at"] = now_iso()
            save_json(F_TASKS, tasks)
            return jsonify(t)
    return jsonify({"error": "not found"}), 404

@app.route("/api/tasks/<int:tid>", methods=["DELETE"])
def api_task_delete(tid):
    tasks = [t for t in load_json(F_TASKS, []) if t.get("id") != tid]
    save_json(F_TASKS, tasks)
    return jsonify({"ok": True})

# ── Habits ───────────────────────────────────
@app.route("/api/habits", methods=["GET"])
def api_habits_get():
    return jsonify(load_json(F_HABITS, []))

@app.route("/api/habits", methods=["POST"])
def api_habits_add():
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "name required"}), 400
    habits = load_json(F_HABITS, [])
    new_id = max([h.get("id", 0) for h in habits] or [0]) + 1
    h = {"id": new_id, "name": name, "streak": 0, "last_done": None, "target": data.get("target", "daily")}
    habits.append(h)
    save_json(F_HABITS, habits)
    return jsonify(h), 201

@app.route("/api/habits/<int:hid>/done", methods=["POST"])
def api_habit_done(hid):
    habits = load_json(F_HABITS, [])
    today = datetime.now().strftime("%Y-%m-%d")
    for h in habits:
        if h.get("id") == hid:
            if h.get("last_done") != today:
                h["streak"] = h.get("streak", 0) + 1
                h["last_done"] = today
                save_json(F_HABITS, habits)
            return jsonify(h)
    return jsonify({"error": "not found"}), 404

# ── Goals ────────────────────────────────────
@app.route("/api/goals", methods=["GET"])
def api_goals_get():
    return jsonify(load_json(F_GOALS, []))

@app.route("/api/goals", methods=["POST"])
def api_goals_add():
    data = request.get_json() or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify({"error": "title required"}), 400
    goals = load_json(F_GOALS, [])
    new_id = max([g.get("id", 0) for g in goals] or [0]) + 1
    g = {"id": new_id, "title": title, "progress": data.get("progress", 0),
         "target": data.get("target", 100), "created_at": now_iso()}
    goals.append(g)
    save_json(F_GOALS, goals)
    return jsonify(g), 201

# ── Health / Diet ────────────────────────────
@app.route("/api/health", methods=["GET"])
def api_health_get():
    return jsonify(load_json(F_HEALTH))

@app.route("/api/health", methods=["POST"])
def api_health_set():
    data = request.get_json() or {}
    h = load_json(F_HEALTH)
    h.update(data)
    h["last_updated"] = now_iso()
    save_json(F_HEALTH, h)
    return jsonify(h)

@app.route("/api/health/water", methods=["POST"])
def api_water():
    h = load_json(F_HEALTH)
    h["water_glasses"] = h.get("water_glasses", 0) + 1
    h["last_updated"] = now_iso()
    save_json(F_HEALTH, h)
    return jsonify(h)

# ── Memory ───────────────────────────────────
@app.route("/api/memory", methods=["GET"])
def api_memory_get():
    return jsonify(load_json(F_MEMORY))

@app.route("/api/memory", methods=["POST"])
def api_memory_set():
    data = request.get_json() or {}
    m = load_json(F_MEMORY)
    m.update(data)
    save_json(F_MEMORY, m)
    return jsonify(m)

# ── Notes ────────────────────────────────────
@app.route("/api/notes", methods=["GET"])
def api_notes_get():
    return jsonify(load_json(F_NOTES, []))

@app.route("/api/notes", methods=["POST"])
def api_notes_add():
    data = request.get_json() or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "text required"}), 400
    notes = load_json(F_NOTES, [])
    new_id = max([n.get("id", 0) for n in notes] or [0]) + 1
    n = {"id": new_id, "text": text, "created_at": now_iso()}
    notes.insert(0, n)
    save_json(F_NOTES, notes)
    return jsonify(n), 201

# ── Islamic ──────────────────────────────────
@app.route("/api/salah")
def api_salah():
    times, city, source = get_salah_times()
    return jsonify({
        "times": times,
        "next": next_salah(),
        "reminder": REMINDERS[datetime.now().day % len(REMINDERS)],
        "city": city,
        "source": source
    })

# ── Vision ───────────────────────────────────
@app.route("/api/vision/snapshot", methods=["POST"])
def api_vision_snapshot():
    return jsonify(vision_snapshot())

@app.route("/api/vision/status")
def api_vision_status():
    with _vision_lock:
        state = dict(_vision_state)
    return jsonify({
        "opencv_installed": HAS_CV2,
        "yolo_installed": HAS_YOLO,
        "model": "YOLO26n" if HAS_YOLO else "OpenCV Haar",
        "state": state
    })

@app.route("/api/vision/motion/start", methods=["POST"])
def api_vision_motion_start():
    return jsonify(vision_start_motion())

@app.route("/api/vision/motion/stop", methods=["POST"])
def api_vision_motion_stop():
    return jsonify(vision_stop_motion())

# ── Salah real-time alert ────────────────────
@app.route("/api/salah/alert")
def api_salah_alert():
    """Returns alert if a prayer is due within 10 min or just started (for dashboard polling)."""
    nxt = next_salah()
    alert = None
    speak = None
    key = None
    if nxt.get("minutes_left") is not None:
        mins = nxt["minutes_left"]
        name = nxt["next"]
        day = datetime.now().strftime("%Y-%m-%d")
        if mins <= 10:
            key = f"{day}-{name}-soon"
            if key not in _salah_reminded:
                alert = f"Salah reminder: {name} in {mins} minutes ({nxt['time']})"
                speak = f"Assalam o Alaikum. {name} prayer in {mins} minutes."
                if mins <= 2:
                    _salah_reminded.add(key)
        if mins == 0 or mins <= 0:
            key = f"{day}-{name}-now"
            if key not in _salah_reminded:
                alert = f"Time for {name} Salah now!"
                speak = f"It is time for {name} prayer. Please pray."
                _salah_reminded.add(key)
    times, city, source = get_salah_times()
    return jsonify({"next": nxt, "alert": alert, "speak": speak, "times": times, "city": city, "source": source})

# ── Media ────────────────────────────────────
@app.route("/api/media/<action>", methods=["POST"])
def api_media(action):
    allowed = ["play_pause", "next", "prev", "volume_up", "volume_down", "mute"]
    if action not in allowed:
        return jsonify({"error": "invalid action"}), 400
    return jsonify(media_action(action))

# ── YouTube Control ──────────────────────────
@app.route("/api/youtube/<action>", methods=["POST"])
def api_youtube(action):
    """Open YouTube search/watch + media key control while tab focused."""
    data = request.get_json() or {}
    system = platform.system()
    if action in ("open", "search", "play_search"):
        query = (data.get("query") or "nasheed").strip()
        # clean accidental "play youtube" prefix from query
        for w in ["play youtube", "youtube", "play", "search"]:
            if query.lower().startswith(w):
                query = query[len(w):].strip()
        query = query or "nasheed"
        url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
        try:
            if system == "Windows":
                os.startfile(url)
            else:
                webbrowser.open(url)
            return jsonify({"ok": True, "action": "open", "url": url, "msg": f"YouTube opened: {query}. Click a video to play."})
        except Exception as e:
            try:
                webbrowser.open(url)
                return jsonify({"ok": True, "url": url, "msg": f"YouTube opened via browser: {query}"})
            except Exception as e2:
                return jsonify({"ok": False, "error": str(e2), "url": url})
    yt_map = {
        "play_pause": "play_pause", "pause": "play_pause", "play": "play_pause",
        "next": "next", "prev": "prev", "skip": "next",
        "volume_up": "volume_up", "volume_down": "volume_down", "mute": "mute",
    }
    if action not in yt_map:
        return jsonify({"error": "invalid action", "allowed": list(yt_map.keys()) + ["open"]}), 400
    result = media_action(yt_map[action])
    result["youtube_action"] = action
    result["tip"] = "YouTube tab focused hona chahiye for play/next keys"
    return jsonify(result)

# ── Chat history (local) ─────────────────────
F_CHAT = MEMORY / "chat_history.json"

def append_chat(role, text):
    hist = load_json(F_CHAT, [])
    hist.append({"role": role, "text": text, "at": now_iso()})
    save_json(F_CHAT, hist[-100:])  # keep last 100

@app.route("/api/chat/history")
def api_chat_history():
    return jsonify(load_json(F_CHAT, []))

@app.route("/api/chat/clear", methods=["POST"])
def api_chat_clear():
    save_json(F_CHAT, [])
    return jsonify({"ok": True})


# ══════════════════════════════════════════════
#  Trained local model (intent + FAQ index)
# ══════════════════════════════════════════════

F_TRAINED = MEMORY / "training" / "trained_index.json"
F_TRAINED_RESOURCE = RESOURCE_DIR / "trained_index.json"
_trained_cache = None

def load_trained():
    global _trained_cache
    if _trained_cache is not None:
        return _trained_cache
    if F_TRAINED.exists():
        _trained_cache = load_json(F_TRAINED, {})
    else:
        _trained_cache = load_json(F_TRAINED_RESOURCE, {})
    return _trained_cache

def _tok(s):
    s = (s or "").lower()
    for ch in "?,.!;:'\"()[]":
        s = s.replace(ch, " ")
    return [w for w in s.split() if len(w) > 1]

def trained_predict(text: str):
    """Score intents/FAQs from local trained index. Returns best match or None."""
    idx = load_trained()
    if not idx or not idx.get("inverted"):
        return None
    tokens = _tok(text)
    if not tokens:
        return None
    scores_intent = {}
    scores_faq = {}
    inv = idx["inverted"]
    for tok in tokens:
        for hit in inv.get(tok, []):
            key = hit["id"]
            w = float(hit.get("w", 1))
            if hit["kind"] == "intent":
                scores_intent[key] = scores_intent.get(key, 0) + w
            else:
                scores_faq[key] = scores_faq.get(key, 0) + w
    best = None
    best_score = 0
    # prefer strong FAQ for question-like
    qlike = any(x in text.lower() for x in ["what", "who", "why", "how", "define", "explain", "kya hai", "kaya hai"])
    if scores_faq and (qlike or max(scores_faq.values()) >= 3):
        fid = max(scores_faq, key=scores_faq.get)
        if scores_faq[fid] >= 2.5:
            faq = idx["faqs"][fid]
            return {"type": "faq", "score": scores_faq[fid], "faq": faq}
    if scores_intent:
        iid = max(scores_intent, key=scores_intent.get)
        if scores_intent[iid] >= 2:
            intent = idx["intents"][iid]
            return {"type": "intent", "score": scores_intent[iid], "intent": intent}
    if scores_faq:
        fid = max(scores_faq, key=scores_faq.get)
        if scores_faq[fid] >= 2:
            return {"type": "faq", "score": scores_faq[fid], "faq": idx["faqs"][fid]}
    return None


# ── Text / Voice Command + Conversation ─────
@app.route("/api/command", methods=["POST"])
def api_command():
    """Strong command + chat engine. Priority: greetings → actions → knowledge → fallback."""
    data = request.get_json() or {}
    original = (data.get("text") or data.get("command") or "").strip()
    raw = " ".join(original.lower().split())
    if not raw:
        return jsonify({"ok": False, "error": "empty command", "speak": False}), 400

    append_chat("user", original)

    def done(msg, actions=None, ok=True, **extra):
        r = {"ok": ok, "command": raw, "response": msg, "actions": actions or [], "speak": True}
        r.update(extra)
        append_chat("illi", msg)
        return jsonify(r)


    # ── Trained model path (local dataset) ──
    pred = trained_predict(original)
    if pred and pred["type"] == "faq":
        faq = pred["faq"]
        return done(faq.get("a") or "", ["trained_faq"])
    if pred and pred["type"] == "intent":
        intent = pred["intent"]
        act = intent.get("response_en") or ""
        if act.startswith("ACTION:"):
            action = act.split(":", 1)[1].strip()
            # map actions into existing handlers by rewriting raw
            if action == "salah":
                nxt = next_salah()
                extra = f" ({nxt['minutes_left']} min)" if nxt.get("minutes_left") is not None else ""
                return done(f"Next Salah: {nxt['next']} at {nxt['time']}{extra} [{nxt.get('city','')}]", ["salah"])
            if action == "water":
                h = load_json(F_HEALTH)
                h["water_glasses"] = h.get("water_glasses", 0) + 1
                h["last_updated"] = now_iso()
                save_json(F_HEALTH, h)
                return done(f"Water logged. Total {h['water_glasses']} glasses.", ["water"])
            if action == "system":
                s = system_status()
                return done(f"CPU {s.get('cpu')}% | RAM {s.get('ram', {}).get('percent')}%")
            if action == "time":
                return done("Abhi time: " + datetime.now().strftime("%I:%M %p"))
            if action == "date":
                return done("Aaj: " + datetime.now().strftime("%A, %d %B %Y"))
            if action == "youtube":
                # fall through — let later youtube block handle using original text
                pass
            elif action == "knowledge":
                results = search_knowledge(original)
                if results:
                    top = results[0]
                    msg = f"[{top.get('source','')}] {top.get('text_en') or ''}"
                    if top.get("text_ur"):
                        msg += " — " + top["text_ur"]
                    return done(msg, ["knowledge"])
            elif action == "research":
                topic = original
                for pfx in ("research ", "what is ", "explain ", "define "):
                    if topic.lower().startswith(pfx):
                        topic = topic[len(pfx):].strip()
                        break
                report = research_topic(topic or original)
                return done((report.get("summary") or report.get("full_text", "")[:500]) or "Research done — see Notes.", ["research"])
            elif action in ("open_app", "add_task", "whatsapp"):
                pass  # existing rule handlers below
            else:
                pass
        else:
            return done(act, ["trained_intent"])


    # ── 1) Greetings (exact / short) ──
    if raw in {"hi", "hello", "hey", "salam", "assalam", "hola", "aoa", "slm"} or raw.startswith(
        ("assalam", "salaam", "salam ", "hi ", "hey ", "hello ")
    ):
        return done(greeting() + "! Main Illi hoon. Task, salah, YouTube (play naat), ya koi sawal — boliye.")

    if any(x in raw for x in ["kaise ho", "kya haal", "how are you", "kesay ho", "kesi ho"]):
        return done("Alhamdulillah theek hoon. Aap kaise hain? Koi command dein ya sawal poochhein.")

    if any(x in raw for x in ["shukriya", "thanks", "thank you", "jazakallah", "jazak"]):
        return done("JazakAllahu Khair! Aur kuch chahiye to batayein.")

    if any(x in raw for x in ["tum kaun", "who are you", "what are you", "apka naam", "your name"]):
        return done("Main Illi hoon — Muhammad Farhan ne banaya. Local assistant: tasks, salah, health, hadith, PDF books, YouTube.")

    if raw in {"madad", "help", "?"} or "kya kar sakti" in raw or "commands" in raw:
        return done(
            "Commands: hi | add task gym | salah | water | play naat | play nasheed | "
            "open youtube quran | hadith mercy | system | briefing | madad"
        )

    # ── 2) Tasks ──
    if raw.startswith("add task") or raw.startswith("task add") or raw.startswith("add "):
        title = raw
        for pfx in ("add task", "task add", "add "):
            if title.startswith(pfx):
                title = title[len(pfx):].strip(" :")
                break
        if title and title not in {"task", "tasks"}:
            tasks = load_json(F_TASKS, [])
            new_id = max([t.get("id", 0) for t in tasks] or [0]) + 1
            tasks.append({"id": new_id, "title": title, "priority": "medium", "completed": False, "created_at": now_iso()})
            save_json(F_TASKS, tasks)
            return done(f"Task add ho gaya: {title}", ["task_added"])

    if any(x in raw for x in ["list task", "show task", "pending task", "mere task", "my tasks"]):
        tasks = [t for t in load_json(F_TASKS, []) if not t.get("completed")]
        if not tasks:
            return done("Koi pending task nahi. MashaAllah!")
        return done(str(len(tasks)) + " pending: " + ", ".join(t["title"] for t in tasks[:6]))

    # ── 3) Health ──
    if raw in {"water", "pani"} or "pani" in raw or "drink water" in raw:
        h = load_json(F_HEALTH)
        h["water_glasses"] = h.get("water_glasses", 0) + 1
        h["last_updated"] = now_iso()
        save_json(F_HEALTH, h)
        return done(f"Water logged. Aaj {h['water_glasses']} glasses.", ["water"])

    if "workout" in raw or raw == "gym":
        h = load_json(F_HEALTH)
        h["workout"] = True
        h["last_updated"] = now_iso()
        save_json(F_HEALTH, h)
        return done("Workout log ho gaya. MashaAllah!", ["workout"])

    # ── 4) YouTube / play ──
    play_triggers = ("play ", "youtube", "open youtube", "yt ", "naat", "nasheed")
    if any(x in raw for x in play_triggers) or raw.startswith("play"):
        if raw.strip() in ("pause", "play/pause", "play pause"):
            media_action("play_pause")
            return done("Play/Pause bhej diya (YouTube/media tab focused rakhein).")
        q = raw
        for w in ("open youtube", "play youtube", "youtube search", "youtube", "play", "open", "search", "on youtube", "yt"):
            q = q.replace(w, " ")
        q = " ".join(q.split()).strip() or "nasheed islamic"
        url = "https://www.youtube.com/results?search_query=" + q.replace(" ", "+")
        try:
            webbrowser.open(url)
        except Exception:
            try:
                if platform.system() == "Windows":
                    os.startfile(url)
                elif platform.system() == "Darwin":
                    subprocess.Popen(["open", url])
                else:
                    subprocess.Popen(["xdg-open", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception as e:
                return done(f"Browser open fail. URL: {url}", ok=False)
        return done(f'YouTube open: "{q}". Browser mein video pe click karke play karein.', ["youtube_open"], url=url)

    if "next" in raw or "skip" in raw:
        media_action("next")
        return done("Next track key bhej di.")
    if "volume up" in raw or "awaz barhao" in raw:
        media_action("volume_up")
        return done("Volume up.")
    if "volume down" in raw or "awaz kam" in raw:
        media_action("volume_down")
        return done("Volume down.")
    if raw == "mute" or "mute" in raw:
        media_action("mute")
        return done("Mute toggle.")

    # ── 5) Salah ──
    if any(x in raw for x in ["salah", "namaz", "prayer", "namaz time", "salah time"]):
        nxt = next_salah()
        extra = f" ({nxt['minutes_left']} min baqi)" if nxt.get("minutes_left") is not None else ""
        return done(f"Next Salah: {nxt['next']} at {nxt['time']}{extra}")

    # ── 6) System ──
    if any(x in raw for x in ["system", "cpu", "ram status", "status system"]):
        s = system_status()
        return done(f"CPU {s.get('cpu')}% | RAM {s.get('ram', {}).get('percent')}% | Disk {s.get('disk', {}).get('percent')}%")

    if raw in {"status", "kaise ho system"} or "online" in raw:
        return done("Alhamdulillah online hoon — local mode, sab data aap ke machine pe.")

    # ── 7) Briefing ──
    if "briefing" in raw or "summary" in raw or "update do" in raw:
        tasks = [t for t in load_json(F_TASKS, []) if not t.get("completed")]
        nxt = next_salah()
        return done(f"{greeting()}. {len(tasks)} pending tasks. Next Salah: {nxt['next']} at {nxt['time']}.")


    # ── Open app ──
    if raw.startswith("open ") or raw.startswith("launch ") or raw.startswith("start "):
        app_name = raw.split(" ", 1)[1].strip() if " " in raw else ""
        # strip "app" word
        app_name = app_name.replace("app", "").strip()
        if app_name:
            res = open_app(app_name)
            if res.get("ok"):
                return done(f"App open karne ki koshish: {app_name}", ["app_open"])
            return done(f"Open fail ({app_name}): {res.get('error', 'unknown')}", ok=False)

    # ── WhatsApp ──
    if "whatsapp" in raw or raw.startswith("message ") or raw.startswith("send message"):
        # patterns: whatsapp 92300... hello  OR  message 92300 hello
        import re
        phone = ""
        m = re.search(r"(\+?\d{10,15})", raw)
        if m:
            phone = m.group(1)
        text = raw
        for w in ["whatsapp", "send message", "message", "send", phone]:
            text = text.replace(w, " ")
        text = " ".join(text.split()).strip() or "Assalam o Alaikum"
        if phone:
            url = "https://wa.me/" + phone.lstrip("+") + "?text=" + urllib_quote(text)
            webbrowser.open(url)
            return done(f"WhatsApp open: {phone}. Message ready — Send dabayein.", ["whatsapp"])
        webbrowser.open("https://web.whatsapp.com")
        return done("WhatsApp Web khol diya.", ["whatsapp"])

    # ── Train books ──
    if raw in ("train books", "train on books", "retrain books", "index books"):
        stats = rebuild_books_trained_index()
        return done(f"Books train ho gaye: {stats.get('books',0)} books, {stats.get('chunks',0)} chunks.", ["books_train"])

    # ── Research ──
    if raw.startswith("research ") or raw.startswith("search about ") or raw.startswith("deep research "):
        topic = raw
        for pfx in ("deep research ", "research ", "search about ", "search "):
            if topic.startswith(pfx):
                topic = topic[len(pfx):].strip()
                break
        if topic:
            report = research_topic(topic)
            summary = report.get("summary") or ""
            msg = f"Research: {topic}\n\n{summary[:600]}"
            if report.get("sources"):
                msg += "\n\nSources: " + ", ".join(s.get("name","") for s in report["sources"][:4])
            msg += "\n\nFull report Notes mein save ho gaya."
            return done(msg, ["research"])


    # ── 8) Explicit hadith / knowledge ──
    if any(x in raw for x in ["hadith", "hadees", "quran", "ayat", "islamic knowledge"]):
        results = search_knowledge(raw)
        if results:
            top = results[0]
            msg = f"[{top.get('source', '')}] {top.get('text_en') or ''}"
            if top.get("text_ur"):
                msg += " — " + top["text_ur"]
            return done(msg, ["knowledge"])
        return done("Is topic pe knowledge base khali hai. Knowledge page se PDF upload karein.")

    # ── 9) Knowledge only if query is meaningful ──
    if len(raw) > 4:
        results = search_knowledge(original)
        if results and results[0].get("score", 0) >= 1:
            top = results[0]
            if top.get("from") == "uploaded_book":
                return done(f"Book '{top.get('source')}': {(top.get('text_en') or '')[:400]}", ["knowledge"])
            msg = f"[{top.get('source', '')}] {top.get('text_en') or ''}"
            if top.get("text_ur"):
                msg += " — " + top["text_ur"]
            return done(msg, ["knowledge"])

    # ── 10) Fallback ──
    return done(
        f'Samajh gayi: "{original}". Clear command try karein — hi, play naat, salah, add task gym, water, hadith mercy, madad.'
    )

# ══════════════════════════════════════════════
#  Islamic Knowledge + PDF Books
# ══════════════════════════════════════════════

F_ISLAMIC = KNOWLEDGE_DIR / "islamic_base.json"
F_BOOKS_INDEX = KNOWLEDGE_DIR / "books_index.json"

def load_islamic_knowledge():
    return load_json(F_ISLAMIC, load_json(RESOURCE_DIR / "islamic_base.json", []))

def load_books_index():
    return load_json(F_BOOKS_INDEX, [])


F_BOOK_TRAINED = KNOWLEDGE_DIR / "books_trained_index.json"

def _book_tokens(s):
    s = (s or "").lower()
    for ch in "?,.!;:'\"()[]{}":
        s = s.replace(ch, " ")
    return [w for w in s.split() if len(w) > 2]

def rebuild_books_trained_index():
    """Train/index all uploaded PDF books for chat retrieval."""
    books = load_books_index()
    inv = {}
    docs = []  # flat list of chunks with meta
    doc_id = 0
    for book in books:
        title = book.get("title") or book.get("filename") or "book"
        bid = book.get("id")
        for ch in book.get("chunks") or []:
            text = ch.get("text") or ""
            if len(text) < 40:
                continue
            docs.append({
                "id": doc_id,
                "book_id": bid,
                "title": title,
                "page": ch.get("page"),
                "text": text
            })
            for tok in set(_book_tokens(text + " " + title)):
                inv.setdefault(tok, []).append(doc_id)
            doc_id += 1
    payload = {
        "version": 1,
        "docs": docs,
        "inverted": inv,
        "stats": {"books": len(books), "chunks": len(docs), "tokens": len(inv)}
    }
    save_json(F_BOOK_TRAINED, payload)
    return payload["stats"]

def search_books_trained(query: str, limit=5):
    idx = load_json(F_BOOK_TRAINED, {})
    if not idx or not idx.get("docs"):
        # try rebuild once
        if load_books_index():
            rebuild_books_trained_index()
            idx = load_json(F_BOOK_TRAINED, {})
    if not idx.get("docs"):
        return []
    tokens = _book_tokens(query)
    if not tokens:
        return []
    scores = {}
    inv = idx.get("inverted") or {}
    for tok in tokens:
        for did in inv.get(tok, []):
            scores[did] = scores.get(did, 0) + 1
    ranked = sorted(scores.items(), key=lambda x: -x[1])[:limit]
    out = []
    docs = idx["docs"]
    for did, sc in ranked:
        if sc < 1:
            continue
        d = docs[did]
        out.append({
            "type": "book",
            "source": d.get("title"),
            "text_en": d.get("text", "")[:600],
            "page": d.get("page"),
            "score": sc,
            "from": "uploaded_book",
            "book_id": d.get("book_id")
        })
    return out

def search_knowledge(query: str, limit=8):
    """Keyword search: Islamic base + trained book index."""
    q = (query or "").lower().strip()
    stop = {"hi", "hey", "hello", "ok", "yes", "no", "a", "the", "hai", "ho", "kya", "what", "is"}
    tokens = [t for t in q.replace(",", " ").replace("?", " ").split() if len(t) > 2 and t not in stop]
    if len(q) < 3 or not tokens:
        return []
    results = []

    for item in load_islamic_knowledge():
        blob = " ".join([
            str(item.get("topic", "")),
            str(item.get("text_en", "")),
            str(item.get("text_ur", "")),
            str(item.get("source", "")),
            " ".join(item.get("tags") or [])
        ]).lower()
        score = sum(1 for tok in tokens if tok in blob)
        if score <= 0:
            continue
        entry = dict(item)
        entry["score"] = score
        entry["from"] = "islamic_base"
        results.append(entry)

    # trained books (stronger retrieval)
    for b in search_books_trained(query, limit=limit):
        results.append(b)

    results.sort(key=lambda x: x.get("score", 0), reverse=True)
    return results[:limit]

def extract_pdf_text(filepath: Path, max_pages=80):
    """Extract text from PDF into page chunks."""
    if not HAS_PYPDF:
        return None, "pypdf not installed. Run: pip install pypdf"
    try:
        reader = PdfReader(str(filepath))
        chunks = []
        for i, page in enumerate(reader.pages[:max_pages]):
            try:
                text = page.extract_text() or ""
            except Exception:
                text = ""
            text = " ".join(text.split())
            if len(text) > 40:
                # split long pages into smaller chunks
                while text:
                    chunks.append({"page": i + 1, "text": text[:1200]})
                    text = text[1200:]
        return chunks, None
    except Exception as e:
        return None, str(e)

@app.route("/api/knowledge", methods=["GET"])
def api_knowledge_list():
    """List built-in Islamic knowledge (+ optional search)."""
    q = request.args.get("q", "").strip()
    if q:
        return jsonify({"results": search_knowledge(q), "query": q})
    items = load_islamic_knowledge()
    return jsonify({"count": len(items), "items": items})

@app.route("/api/knowledge/search", methods=["POST"])
def api_knowledge_search():
    data = request.get_json() or {}
    q = (data.get("q") or data.get("query") or "").strip()
    return jsonify({"results": search_knowledge(q), "query": q})

@app.route("/api/knowledge/random")
def api_knowledge_random():
    items = load_islamic_knowledge()
    if not items:
        return jsonify({"error": "empty knowledge base"})
    import random
    item = random.choice(items)
    return jsonify(item)

@app.route("/api/books", methods=["GET"])
def api_books_list():
    books = load_books_index()
    # don't send full chunks in list
    summary = [{
        "id": b.get("id"),
        "title": b.get("title"),
        "filename": b.get("filename"),
        "pages_indexed": b.get("pages_indexed", 0),
        "chunks": len(b.get("chunks") or []),
        "uploaded_at": b.get("uploaded_at")
    } for b in books]
    return jsonify({"books": summary, "pypdf": HAS_PYPDF})

@app.route("/api/books/upload", methods=["POST"])
def api_books_upload():
    """Upload a PDF Islamic/other book → extract text → store in local memory."""
    if "file" not in request.files:
        return jsonify({"error": "No file. Use form field name: file"}), 400
    f = request.files["file"]
    if not f.filename:
        return jsonify({"error": "Empty filename"}), 400
    name = f.filename
    if not name.lower().endswith(".pdf"):
        return jsonify({"error": "Only PDF files are supported"}), 400
    if len(name) > 120:
        return jsonify({"error": "Filename is too long."}), 400

    safe = secure_filename(name)
    if not safe:
        return jsonify({"error": "Filename is not usable."}), 400
    safe = safe[:80]
    dest = (BOOKS_DIR / safe).resolve()
    if dest.parent != BOOKS_DIR.resolve():
        return jsonify({"error": "Unsafe filename."}), 400
    if dest.exists():
        stem = dest.stem
        suffix = dest.suffix
        collision_id = 2
        while dest.exists():
            candidate = f"{stem}_{collision_id}{suffix}"
            dest = (BOOKS_DIR / candidate).resolve()
            safe = candidate
            collision_id += 1
        if dest.parent != BOOKS_DIR.resolve():
            return jsonify({"error": "Unsafe filename."}), 400
    try:
        f.save(str(dest))
    except OSError:
        try:
            dest.unlink(missing_ok=True)
        except OSError:
            pass
        return jsonify({"error": "Could not save the PDF to local storage."}), 500
    if dest.stat().st_size > 20 * 1024 * 1024:
        try:
            dest.unlink(missing_ok=True)
        except OSError:
            pass
        return jsonify({"error": "PDF exceeds the 20 MB upload limit."}), 413

    chunks, err = extract_pdf_text(dest)
    if err:
        try:
            dest.unlink(missing_ok=True)
        except OSError:
            pass
        return jsonify({"error": err, "saved_file": safe, "hint": "pip install pypdf"}), 500
    if not chunks:
        try:
            dest.unlink(missing_ok=True)
        except OSError:
            pass
        return jsonify({"error": "No extractable text (scanned PDF needs OCR)", "saved_file": safe}), 400

    books = load_books_index()
    new_id = max([b.get("id", 0) for b in books] or [0]) + 1
    title = request.form.get("title") or Path(name).stem
    entry = {
        "id": new_id,
        "title": title,
        "filename": safe,
        "pages_indexed": len(set(c["page"] for c in chunks)),
        "chunks": chunks[:200],  # cap memory
        "uploaded_at": now_iso()
    }
    books.append(entry)
    save_json(F_BOOKS_INDEX, books)
    stats = rebuild_books_trained_index()
    return jsonify({
        "ok": True,
        "id": new_id,
        "title": title,
        "chunks": len(entry["chunks"]),
        "pages_indexed": entry["pages_indexed"],
        "trained": stats,
        "msg": f"Book '{title}' train/index ho gayi ({stats.get('chunks',0)} chunks). Chat mein is book se poochho."
    }), 201


@app.route("/api/books/train", methods=["POST"])
def api_books_train():
    """Re-train / rebuild search index from all uploaded books."""
    stats = rebuild_books_trained_index()
    return jsonify({"ok": True, "stats": stats, "msg": f"Books trained: {stats}"})

@app.route("/api/books/<int:book_id>", methods=["DELETE"])
def api_books_delete(book_id):
    books = load_books_index()
    books = [b for b in books if b.get("id") != book_id]
    save_json(F_BOOKS_INDEX, books)
    rebuild_books_trained_index()
    return jsonify({"ok": True})

# ── Morning / Evening Briefing ───────────────
@app.route("/api/briefing")
def api_briefing():
    tasks = load_json(F_TASKS, [])
    habits = load_json(F_HABITS, [])
    health = load_json(F_HEALTH)
    pending = [t for t in tasks if not t.get("completed")]
    nxt = next_salah()
    return jsonify({
        "greeting": greeting(),
        "date": datetime.now().strftime("%A, %d %B %Y"),
        "pending_tasks": [{"id": t["id"], "title": t["title"], "priority": t.get("priority")} for t in pending[:5]],
        "habits": habits,
        "salah_next": nxt,
        "water": health.get("water_glasses", 0),
        "reminder": REMINDERS[datetime.now().day % len(REMINDERS)],
        "system": system_status()
    })

# ── Founder ──────────────────────────────────
@app.route("/api/founder")
def api_founder():
    data = load_json(MEMORY / "founder.json", load_json(RESOURCE_DIR / "founder.json", {
        "name": "Muhammad Farhan",
        "title": "AI & Machine Learning Student | Co-Founder at MRS | N8n Automation | Python & Data Science Enthusiast",
        "roles": ["Co-Founder at MRS", "N8n Automation Enthusiast", "AI & Machine Learning Student"], "location": "Lahore, Punjab, Pakistan",
        "linkedin": "https://www.linkedin.com/in/muhammadfarhanmrs",
        "github": "https://github.com/Farhanillahiclass",
        "website": "https://www.mrsplatform.live",
        "youtube": "https://www.youtube.com/@FarhanMRSDeveloper",
        "instagram": "https://instagram.com/let_revive_the_world",
        "focus": ["LLMs", "AI Agents", "RAG", "Deep Learning", "FastAPI", "n8n Automation"],
        "projects": ["ILLI AI Assistant", "Galaxy Classification (SDSS)", "Exoplanet Detection", "Quantum Star Simulation"],
        "quote": "Building AI that creates real-world impact through intelligent software, automation, and open-source innovation."
    }))
    return jsonify(data)

# ── Settings ─────────────────────────────────
@app.route("/api/settings", methods=["GET"])
def api_settings_get():
    return jsonify(load_json(F_SETTINGS))

@app.route("/api/settings", methods=["POST"])
def api_settings_set():
    data = request.get_json() or {}
    s = load_json(F_SETTINGS)
    s.update(data)
    save_json(F_SETTINGS, s)
    return jsonify(s)

# ══════════════════════════════════════════════
#  Run
# ══════════════════════════════════════════════


# ══════════════════════════════════════════════
#  App Launcher (Windows / cross-platform)
# ══════════════════════════════════════════════

# Common app aliases → how to open on Windows
APP_ALIASES = {
    "chrome": ["chrome", "google chrome", "google-chrome"],
    "edge": ["msedge", "edge", "microsoft edge"],
    "firefox": ["firefox"],
    "notepad": ["notepad"],
    "calculator": ["calc", "calculator"],
    "explorer": ["explorer", "file explorer", "files"],
    "cmd": ["cmd", "command prompt", "terminal"],
    "powershell": ["powershell"],
    "code": ["code", "vscode", "vs code"],
    "spotify": ["spotify"],
    "whatsapp": ["whatsapp", "whatsapp desktop"],
    "telegram": ["telegram"],
    "discord": ["discord"],
    "word": ["winword", "word", "microsoft word"],
    "excel": ["excel", "microsoft excel"],
    "powerpoint": ["powerpnt", "powerpoint"],
    "paint": ["mspaint", "paint"],
    "settings": ["ms-settings:", "settings"],
    "youtube": None,  # browser
}

def list_running_apps():
    """List running process names (real-time)."""
    if not HAS_PSUTIL:
        return []
    names = set()
    try:
        for proc in psutil.process_iter(["name"]):
            n = (proc.info.get("name") or "").replace(".exe", "")
            if n and len(n) > 1:
                names.add(n)
    except Exception:
        pass
    return sorted(names, key=str.lower)[:80]

def open_app(name: str):
    """Try to open an application by friendly name."""
    name = (name or "").strip().lower()
    if not name:
        return {"ok": False, "error": "no app name"}
    system = platform.system()

    # YouTube special
    if "youtube" in name:
        webbrowser.open("https://www.youtube.com")
        return {"ok": True, "app": "youtube", "method": "browser"}

    # WhatsApp web
    if name in ("whatsapp web", "wa web"):
        webbrowser.open("https://web.whatsapp.com")
        return {"ok": True, "app": "whatsapp web", "method": "browser"}

    # Resolve alias
    cmd = name
    for canonical, aliases in APP_ALIASES.items():
        if aliases and (name == canonical or name in aliases):
            cmd = aliases[0] if not aliases[0].endswith(":") else aliases[0]
            break

    try:
        if system == "Windows":
            if cmd.startswith("ms-settings"):
                os.startfile(cmd)
            else:
                allowed_commands = {
                    "chrome", "msedge", "firefox", "notepad", "calc", "explorer",
                    "cmd", "powershell", "code", "spotify", "winword", "excel",
                    "powerpnt", "mspaint",
                }
                if cmd not in allowed_commands:
                    return {"ok": False, "error": "App is not in the supported launch allowlist", "app": name}
                subprocess.Popen([cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return {"ok": True, "app": name, "cmd": cmd, "method": "start"}
        elif system == "Darwin":
            subprocess.Popen(["open", "-a", name])
            return {"ok": True, "app": name, "method": "open -a"}
        else:
            subprocess.Popen([cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return {"ok": True, "app": name, "method": "exec"}
    except Exception as e:
        # last try: webbrowser for http apps
        return {"ok": False, "error": str(e), "app": name}

@app.route("/api/apps/running")
def api_apps_running():
    return jsonify({"apps": list_running_apps(), "count": len(list_running_apps())})

@app.route("/api/apps/open", methods=["POST"])
def api_apps_open():
    data = request.get_json() or {}
    name = data.get("name") or data.get("app") or ""
    return jsonify(open_app(name))

# ══════════════════════════════════════════════
#  WhatsApp Web helper
# ══════════════════════════════════════════════

@app.route("/api/whatsapp/send", methods=["POST"])
def api_whatsapp_send():
    """Open WhatsApp Web / wa.me with pre-filled message. User confirms Send in browser."""
    data = request.get_json() or {}
    phone = (data.get("phone") or "").strip().replace(" ", "").replace("-", "")
    text = (data.get("text") or data.get("message") or "").strip()
    if not text and not phone:
        return jsonify({"ok": False, "error": "phone or text required"}), 400
    if phone:
        # ensure country code without +
        phone = phone.lstrip("+")
        url = f"https://wa.me/{phone}?text=" + urllib_quote(text)
    else:
        url = "https://web.whatsapp.com"
    try:
        webbrowser.open(url)
        return jsonify({
            "ok": True,
            "url": url,
            "msg": "WhatsApp khol diya. Message pre-filled hai — Send pe click karein." if phone else "WhatsApp Web opened."
        })
    except Exception as e:
        return jsonify({"ok": False, "error": str(e), "url": url})

def urllib_quote(s):
    import urllib.parse
    return urllib.parse.quote(s)

# ══════════════════════════════════════════════
#  Research engine (Wikipedia + web snippets)
# ══════════════════════════════════════════════

def _http_json(url, timeout=10):
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "IlliResearch/1.0 (personal assistant)"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))

def _normalize_research_query(topic: str) -> str:
    t = " ".join((topic or "").strip().split())
    low = t.lower()
    # strip question prefixes
    for pfx in ("what is ", "what's ", "whats ", "who is ", "define ", "explain ", "tell me about ", "about "):
        if low.startswith(pfx):
            t = t[len(pfx):].strip()
            low = t.lower()
            break
    # common aliases
    aliases = {
        "ai": "Artificial intelligence",
        "ml": "Machine learning",
        "nlp": "Natural language processing",
        "llm": "Large language model",
        "cv": "Computer vision",
        "agi": "Artificial general intelligence",
        "chatgpt": "ChatGPT",
        "islam": "Islam",
    }
    if low in aliases:
        return aliases[low]
    return t or topic

def research_topic(topic: str, depth="deep"):
    """Better research: normalize query → Wikipedia search → best page summary → related → scholar links."""
    import urllib.parse
    original = (topic or "").strip()
    if not original:
        return {"ok": False, "error": "empty topic"}

    query = _normalize_research_query(original)
    report = {
        "topic": original,
        "resolved_query": query,
        "sections": [],
        "sources": [],
        "summary": "",
        "ok": True,
    }

    best_title = None
    # 1) Wikipedia title search (fixes "WHAT IS AI" 404)
    try:
        q = urllib.parse.urlencode({"q": query, "limit": 8})
        data = _http_json(f"https://en.wikipedia.org/w/rest.php/v1/search/title?{q}")
        pages = data.get("pages") or []
        if pages:
            best_title = pages[0].get("title")
            related = [p.get("title") for p in pages[1:6] if p.get("title")]
            if related:
                report["sections"].append({"title": "Related topics", "content": ", ".join(related)})
    except Exception as e:
        report["sections"].append({"title": "Search note", "content": f"Title search: {e}"})

    if not best_title:
        best_title = query.replace(" ", "_")

    # 2) Main summary
    try:
        title_enc = urllib.parse.quote(best_title.replace(" ", "_"))
        data = _http_json(f"https://en.wikipedia.org/api/rest_v1/page/summary/{title_enc}")
        extract = data.get("extract") or ""
        page_url = (data.get("content_urls") or {}).get("desktop", {}).get("page") or ""
        if extract:
            report["summary"] = extract
            report["sections"].insert(0, {"title": f"Overview — {data.get('title') or best_title}", "content": extract})
            report["sources"].append({"name": "Wikipedia", "url": page_url})
        else:
            report["sections"].insert(0, {"title": "Overview", "content": "No extract found for this title."})
    except Exception as e:
        report["sections"].insert(0, {"title": "Overview", "content": f"Could not load Wikipedia summary: {e}"})

    # 3) Extra related page extracts (only if titles look relevant — skip pure song noise when query is technical)
    try:
        q = urllib.parse.urlencode({"q": query, "limit": 5})
        data = _http_json(f"https://en.wikipedia.org/w/rest.php/v1/search/title?{q}")
        for p in (data.get("pages") or [])[1:4]:
            tit = p.get("title")
            if not tit or tit == best_title:
                continue
            try:
                te = urllib.parse.quote(tit.replace(" ", "_"))
                d2 = _http_json(f"https://en.wikipedia.org/api/rest_v1/page/summary/{te}", timeout=8)
                ex = d2.get("extract") or ""
                if ex and len(ex) > 80:
                    report["sections"].append({"title": tit, "content": ex})
                    u = (d2.get("content_urls") or {}).get("desktop", {}).get("page") or ""
                    if u:
                        report["sources"].append({"name": tit, "url": u})
            except Exception:
                pass
    except Exception:
        pass

    # 4) Academic links
    tq = urllib.parse.quote(query)
    report["sections"].append({
        "title": "Academic papers & articles (open these)",
        "content": (
            f"Google Scholar: https://scholar.google.com/scholar?q={tq}\n"
            f"Semantic Scholar: https://www.semanticscholar.org/search?q={tq}\n"
            f"arXiv: https://arxiv.org/search/?query={tq}&searchtype=all\n"
            f"PubMed: https://pubmed.ncbi.nlm.nih.gov/?term={tq}\n"
            f"ResearchGate: https://www.researchgate.net/search/publication?q={tq}"
        )
    })
    report["sources"].extend([
        {"name": "Google Scholar", "url": f"https://scholar.google.com/scholar?q={tq}"},
        {"name": "Semantic Scholar", "url": f"https://www.semanticscholar.org/search?q={tq}"},
        {"name": "arXiv", "url": f"https://arxiv.org/search/?query={tq}&searchtype=all"},
    ])

    lines = [f"# Research Report: {original}\n", f"_Resolved as: {query}_\n"]
    if report["summary"]:
        lines.append("## Executive Summary\n" + report["summary"] + "\n")
    for sec in report["sections"]:
        lines.append(f"## {sec['title']}\n{sec['content']}\n")
    lines.append("## Sources")
    for s in report["sources"]:
        lines.append(f"- {s.get('name')}: {s.get('url')}")
    lines.append("\n_Generated by Illi. Verify claims from primary sources._")
    report["full_text"] = "\n".join(lines)

    notes = load_json(F_NOTES, [])
    notes.insert(0, {
        "id": max([n.get("id", 0) for n in notes] or [0]) + 1,
        "title": f"Research: {original[:60]}",
        "content": report["full_text"][:8000],
        "created_at": now_iso()
    })
    save_json(F_NOTES, notes[:50])
    return report

@app.route("/api/research", methods=["POST"])
def api_research():
    data = request.get_json() or {}
    topic = data.get("topic") or data.get("q") or ""
    return jsonify(research_topic(topic))


def main():
    print("=" * 58)
    print("  ILLI AI v1.2.7 — Local Personal Assistant")
    print("  Created by Muhammad Farhan")
    print("=" * 58)
    print(f"  psutil  : {'OK' if HAS_PSUTIL else 'missing (pip install psutil)'}")
    print(f"  OpenCV  : {'OK' if HAS_CV2 else 'missing (pip install opencv-python)'}")
    print()
    print("  Dashboard -> http://127.0.0.1:5000")
    print("  All data stays local.")
    print("  Press Ctrl+C to stop.")
    print()
    host = "127.0.0.1"
    if os.environ.get("ILLI_ALLOW_REMOTE") == "1":
        if not os.environ.get("ILLI_AUTH_TOKEN"):
            raise RuntimeError(
                "ILLI_ALLOW_REMOTE=1 requires ILLI_AUTH_TOKEN. "
                "Refusing to expose the unauthenticated dashboard."
            )
        host = os.environ.get("ILLI_HOST", "127.0.0.1")
        cert = os.environ.get("ILLI_TLS_CERT")
        key = os.environ.get("ILLI_TLS_KEY")
        if not cert or not key:
            raise RuntimeError(
                "Remote access requires ILLI_TLS_CERT and ILLI_TLS_KEY. "
                "Refusing to start the dashboard over unencrypted HTTP."
            )
        if not Path(cert).is_file() or not Path(key).is_file():
            raise RuntimeError("ILLI_TLS_CERT or ILLI_TLS_KEY points to a missing file.")
        print(f"  Remote access -> explicitly enabled on {host}:5000")
        print("  Remote access requires ILLI_AUTH_TOKEN.")
        app.run(
            host=host,
            port=5000,
            debug=False,
            threaded=True,
            ssl_context=(cert, key),
        )
    else:
        app.run(host=host, port=5000, debug=False, threaded=True)


if __name__ == "__main__":
    main()
