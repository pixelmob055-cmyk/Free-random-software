#!/usr/bin/env python3
"""
sys-snapshot — your machine, on one screen, in plain words.

    sys-snapshot

Reads /etc/os-release and /proc, and prints the things you actually
want to know: OS, kernel, CPU, memory, disk, uptime. No phoning home,
no dependencies — every Linux box already has these files.
One file, Python standard library only. Works on any Arch machine.

Part of Free-Random-Software:
    https://github.com/pixelmob055-cmyk/Free-random-software
Idea by pixel mob. Code by Wren. MIT license.
"""
import os
import platform
import shutil
import sys
import time

VERSION = "1.0.0"


def read_first(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def os_name():
    for line in read_first("/etc/os-release").splitlines():
        if line.startswith("PRETTY_NAME="):
            return line.split("=", 1)[1].strip().strip('"')
    return platform.system()


def cpu_name():
    for line in read_first("/proc/cpuinfo").splitlines():
        if line.startswith("model name"):
            return line.split(":", 1)[1].strip()
    return platform.machine()


def memory():
    info = {}
    for line in read_first("/proc/meminfo").splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0] in ("MemTotal:", "MemAvailable:"):
            info[parts[0]] = int(parts[1])  # kB
    total = info.get("MemTotal:", 0) / 1024 / 1024
    avail = info.get("MemAvailable:", 0) / 1024 / 1024
    return total, total - avail


def uptime():
    try:
        seconds = float(read_first("/proc/uptime").split()[0])
    except (ValueError, IndexError):
        return "unknown"
    days, seconds = divmod(int(seconds), 86400)
    hours, seconds = divmod(seconds, 3600)
    minutes = seconds // 60
    if days:
        return "%d days, %d hours" % (days, hours)
    if hours:
        return "%d hours, %d minutes" % (hours, minutes)
    return "%d minutes" % minutes


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-version", "--version"):
        print("sys-snapshot " + VERSION)
        return 0
    total_gb, used_gb = memory()
    disk = shutil.disk_usage("/")
    user = os.environ.get("USER", "unknown")
    host = platform.node()
    print("sys-snapshot — %s@%s" % (user, host))
    print("  OS:      %s" % os_name())
    print("  Kernel:  %s" % platform.release())
    print("  CPU:     %s (%d threads)" % (cpu_name(), os.cpu_count() or 1))
    print("  Memory:  %.1f of %.1f GB used" % (used_gb, total_gb))
    print("  Disk /:  %.1f of %.1f GB used" % (disk.used / 1e9, disk.total / 1e9))
    print("  Uptime:  %s" % uptime())
    print("  Shell:   %s" % os.environ.get("SHELL", "unknown"))
    print("  Time:    %s" % time.strftime("%Y-%m-%d %H:%M"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
