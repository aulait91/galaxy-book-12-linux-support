# SPDX-License-Identifier: GPL-2.0-only
"""Root-side socket activation; input is exactly one brightness ratio, 0..10000."""
from pathlib import Path
import os
import select
import socket
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import HIGH, LOW, Panel


def suspend_offset():
    return time.clock_gettime(time.CLOCK_BOOTTIME) - time.monotonic()


def run():
    if os.environ.get("LISTEN_PID") != str(os.getpid()) or os.environ.get("LISTEN_FDS") != "1":
        raise RuntimeError("requires systemd socket activation")
    sock = socket.socket(fileno=3)
    sock.setblocking(False)
    panel = None
    target = applied = None
    offset = suspend_offset()
    delayed_until = last_write = 0.0
    failed = False
    dpms = Path("/sys/class/backlight/intel_backlight").resolve().parent / "dpms"
    while True:
        ready, _, _ = select.select([sock], [], [], 1.0)
        if ready:
            for _ in range(32):
                try:
                    message = sock.recv(3)
                except BlockingIOError:
                    break
                ratio = int.from_bytes(message, "big")
                if len(message) == 2 and ratio <= 10000:
                    target = LOW + (ratio * (HIGH - LOW) + 5000) // 10000
        now = time.monotonic()
        observed_offset = suspend_offset()
        waking = observed_offset - offset > 0.5
        offset = observed_offset
        try:
            on = dpms.read_text().strip() == "On"
        except OSError:
            on = False
        if waking or not on:
            if panel is not None:
                panel.close()
                panel = None
            applied = None
            delayed_until = now + 1.2
        if failed or target is None or target == applied or not on or now < delayed_until:
            continue
        # Coalesce a burst into the latest target. No queue of register transactions.
        if now - last_write < 0.12:
            time.sleep(0.12 - (now - last_write))
            if select.select([sock], [], [], 0)[0]:
                continue
        try:
            if panel is None:
                panel = Panel()
            panel.set(target)
            applied = target
            last_write = time.monotonic()
            print("Applied panel level", applied, flush=True)
        except (OSError, RuntimeError) as exc:
            print("Panel transfer stopped:", exc, flush=True)
            if panel is not None:
                panel.close()
                panel = None
            failed = True
            # One recovery attempt. Further commands require an operator restart.
            try:
                recovery = Panel()
                try:
                    recovery.set(HIGH)
                finally:
                    recovery.close()
                print("Recovered high level; control paused", flush=True)
            except (OSError, RuntimeError) as recovery_error:
                print("High-level recovery failed:", recovery_error, flush=True)


if __name__ == "__main__":
    run()
