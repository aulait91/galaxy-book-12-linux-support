# SPDX-License-Identifier: GPL-2.0-only
"""SM-W720 internal AMOLED. The only hardware commands accepted are bounded levels."""
import ctypes
import hashlib
import os
from pathlib import Path
import re
import stat
import sys
import time

ROOT = Path(__file__).resolve().parent
PANEL_ID = bytes.fromhex("4c8329a0")  # Samsung Display SDC:a029
PANEL_FINGERPRINT = "8dee360775ae0ff9fca343e77cd568c11ab2cdfcedfa250d13e47f5c61b6efe1"
HIGH = 101
LOW = 50


def matches_panel(edid):
    if (len(edid) != 128 or edid[:8] != b"\x00\xff\xff\xff\xff\xff\xff\x00" or
            edid[8:12] != PANEL_ID or edid[126] != 0 or sum(edid) % 256):
        return False
    model = bytearray(edid)
    model[12:18] = bytes(6)  # Unit serial number and manufacture date.
    for offset in (54, 72, 90, 108):
        if model[offset:offset + 4] == b"\x00\x00\x00\xff":
            model[offset + 5:offset + 18] = bytes(13)
    model[127] = 0  # Removing per-unit fields changes the original checksum.
    return hashlib.sha256(model).hexdigest() == PANEL_FINGERPRINT


def identify():
    dmi = Path("/sys/class/dmi/id")
    if ((dmi / "sys_vendor").read_text().strip() != "SAMSUNG ELECTRONICS CO., LTD." or
            (dmi / "product_name").read_text().strip() != "Galaxy Book 12" or
            (dmi / "board_name").read_text().strip() != "SM-W720NZKAKOO"):
        raise RuntimeError("unexpected computer")
    backlight = Path("/sys/class/backlight/intel_backlight").resolve(strict=True)
    for aux in Path("/sys/class/drm_dp_aux_dev").glob("drm_dp_aux*"):
        connector = (aux / "device").resolve(strict=True)
        if not re.fullmatch(r"card[0-9]+-eDP-1", connector.name) or connector != backlight.parent:
            continue
        if (connector / "status").read_text().strip() != "connected":
            continue
        if (connector.parent / "device/driver").resolve().name != "i915":
            continue
        if not matches_panel((connector / "edid").read_bytes()):
            continue
        major, minor = map(int, (aux / "dev").read_text().split(":"))
        return Path("/dev") / aux.name, os.makedev(major, minor)
    raise RuntimeError("verified internal panel missing")


def checked(code):
    if code < 0:
        raise OSError(-code, os.strerror(-code))


class Panel:
    def __init__(self):
        path, device = identify()
        self.fd = os.open(path, os.O_RDWR | os.O_CLOEXEC | os.O_NOFOLLOW)
        try:
            info = os.fstat(self.fd)
            if not stat.S_ISCHR(info.st_mode) or info.st_rdev != device:
                raise RuntimeError("AUX device mismatch")
            self.lib = ctypes.CDLL(str(ROOT / "libamoled.so"))
            self.lib.panel_init.argtypes = [ctypes.c_int]
            self.lib.panel_set.argtypes = [ctypes.c_int]
            checked(self.lib.panel_init(self.fd))
        except BaseException:
            os.close(self.fd)
            raise

    def set(self, level):
        if not LOW <= level <= HIGH:
            raise ValueError("out-of-range panel level")
        checked(self.lib.panel_set(level))

    def close(self):
        os.close(self.fd)


def main(command):
    if command == "check":
        print("Verified:", identify()[0])
        return
    if command not in ("restore", "trial-high", "trial-mid", "trial-low"):
        raise ValueError("unknown command")
    if command != "restore" and Path("/sys/class/power_supply/ADP1/online").read_text().strip() != "1":
        raise RuntimeError("attach charger for trial")
    panel = Panel()
    try:
        panel.set(HIGH)
        if command != "restore":
            time.sleep(2)
            level = {"trial-high": 94, "trial-mid": 73, "trial-low": LOW}[command]
            panel.set(level)
            print("Panel level", level, flush=True)
            time.sleep(8)
            panel.set(HIGH)
        print("Panel level", HIGH, flush=True)
    finally:
        panel.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(2)
    main(sys.argv[1])
