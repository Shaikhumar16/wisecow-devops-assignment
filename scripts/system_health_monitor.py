#!/usr/bin/env python3
"""Monitor CPU, memory, disk usage and process count on Linux."""

import argparse
import os
import shutil
import time
from datetime import datetime

def read_cpu():
    with open("/proc/stat", encoding="utf-8") as f:
        values = list(map(int, f.readline().split()[1:]))
    idle = values[3] + (values[4] if len(values) > 4 else 0)
    return sum(values), idle

def cpu_percent():
    total1, idle1 = read_cpu()
    time.sleep(1)
    total2, idle2 = read_cpu()
    delta = total2 - total1
    return 0.0 if delta == 0 else (1 - (idle2 - idle1) / delta) * 100

def memory_percent():
    values = {}
    with open("/proc/meminfo", encoding="utf-8") as f:
        for line in f:
            key, value = line.split(":", 1)
            values[key] = int(value.strip().split()[0])
    total = values["MemTotal"]
    available = values.get("MemAvailable", values.get("MemFree", 0))
    return (total - available) / total * 100

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", default="/", help="Filesystem mount/path to inspect")
    parser.add_argument("--cpu", type=float, default=80)
    parser.add_argument("--memory", type=float, default=80)
    parser.add_argument("--disk", type=float, default=80)
    parser.add_argument("--processes", type=int, default=300)
    parser.add_argument("--log", default="system_health.log")
    args = parser.parse_args()

    if not os.path.exists("/proc/stat"):
        raise SystemExit("This script requires Linux /proc.")

    cpu = cpu_percent()
    memory = memory_percent()
    usage = shutil.disk_usage(args.path)
    disk = usage.used / usage.total * 100
    processes = sum(name.isdigit() for name in os.listdir("/proc"))

    alerts = []
    if cpu > args.cpu: alerts.append(f"CPU {cpu:.1f}% > {args.cpu}%")
    if memory > args.memory: alerts.append(f"Memory {memory:.1f}% > {args.memory}%")
    if disk > args.disk: alerts.append(f"Disk {disk:.1f}% > {args.disk}%")
    if processes > args.processes: alerts.append(f"Processes {processes} > {args.processes}")

    report = [
        f"Time: {datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"CPU: {cpu:.1f}%",
        f"Memory: {memory:.1f}%",
        f"Disk ({args.path}): {disk:.1f}%",
        f"Processes: {processes}",
        "ALERT: " + "; ".join(alerts) if alerts else "Status: HEALTHY",
    ]
    output = "\n".join(report)
    print(output)
    with open(args.log, "a", encoding="utf-8") as log:
        log.write(output + "\n" + "-" * 50 + "\n")

if __name__ == "__main__":
    main()
