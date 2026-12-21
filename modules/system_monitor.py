"""Illi System Monitor — Local CPU / RAM / Disk / Battery"""

try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False


class SystemMonitor:
    def __init__(self):
        self.available = HAS_PSUTIL

    def get_cpu(self) -> float:
        return psutil.cpu_percent(interval=0.5) if self.available else 0.0

    def get_ram(self) -> dict:
        if not self.available:
            return {"percent": 0, "used_gb": 0, "total_gb": 0}
        m = psutil.virtual_memory()
        return {
            "percent": m.percent,
            "used_gb": round(m.used / (1024**3), 2),
            "total_gb": round(m.total / (1024**3), 2)
        }

    def get_disk(self) -> dict:
        if not self.available:
            return {"percent": 0}
        d = psutil.disk_usage("/")
        return {
            "percent": d.percent,
            "used_gb": round(d.used / (1024**3), 2),
            "total_gb": round(d.total / (1024**3), 2)
        }

    def get_battery(self) -> dict:
        if not self.available:
            return {"percent": None, "plugged": None}
        b = psutil.sensors_battery()
        if not b:
            return {"percent": None, "plugged": None}
        return {"percent": b.percent, "plugged": b.power_plugged}

    def full_status(self) -> dict:
        return {
            "cpu": self.get_cpu(),
            "ram": self.get_ram(),
            "disk": self.get_disk(),
            "battery": self.get_battery()
        }
