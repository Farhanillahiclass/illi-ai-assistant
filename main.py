#!/usr/bin/env python3
"""
ILLI AI — Local Personal Assistant
Created by Muhammad Farhan

Run: python main.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from core.illi_core import IlliCore
from modules.system_monitor import SystemMonitor
from modules.task_manager import TaskManager
from modules.islamic_tools import IslamicTools


def main():
    print("=" * 52)
    print("  ILLI AI — Local Personal Assistant")
    print("  Created by Muhammad Farhan")
    print("=" * 52)
    print()

    illi = IlliCore()
    print(illi.greeting())
    print()

    status = illi.status()
    print(f"  Status  : {status['status']}")
    print(f"  Version : {status['version']}")
    print(f"  Mode    : {status['mode']}")
    print()

    monitor = SystemMonitor()
    if monitor.available:
        stats = monitor.full_status()
        print("  --- System Snapshot ---")
        print(f"  CPU     : {stats['cpu']}%")
        print(f"  RAM     : {stats['ram']['percent']}%")
        print(f"  Disk    : {stats['disk']['percent']}%")
        if stats["battery"]["percent"] is not None:
            print(f"  Battery : {stats['battery']['percent']}%")
        print()
    else:
        print("  [Note] Install psutil: pip install psutil")
        print()

    islamic = IslamicTools()
    print("  --- Islamic Tools ---")
    print(f"  {islamic.next_salah()}")
    print(f"  Reminder: {islamic.daily_reminder()}")
    print()

    tasks = TaskManager()
    print(f"  Pending Tasks: {len(tasks.list_pending())}")
    print()
    print("  Web dashboard → run `illi-ai` or `python -m illi_ai`")
    print("  This terminal overview writes its helper memory to the checkout.")
    print()
    print("  BarakAllahu feek. Ready to assist InshaAllah.")


if __name__ == "__main__":
    main()
