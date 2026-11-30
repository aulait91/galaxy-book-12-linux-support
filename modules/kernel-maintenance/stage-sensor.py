#!/usr/bin/python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build and sign the two SAM0201 modules in a new private output directory."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile

RELEASE = "7.3.6-300.fc45.x86_64"
BUILDER = Path(__file__).resolve().parents[1] / "accelerometer" / "build.sh"
NAMES = ("st_accel.ko", "st_accel_i2c.ko")
TRAILER = b"~Module signature appended~\n"


def verify(module, certificate, scratch):
    data = module.read_bytes()
    if not data.endswith(TRAILER):
        raise ValueError("Missing kernel signature")
    end = len(data) - len(TRAILER) - 12
    header = data[end:end + 12]
    size = int.from_bytes(header[-4:], "big")
    if end < 1 or header[:8] != bytes([0, 0, 2, 0, 0, 0, 0, 0]) or not 0 < size < end:
        raise ValueError("Invalid PKCS#7 signature boundary")
    payload = scratch / "payload"
    sig = scratch / "signature"
    payload.write_bytes(data[:end - size])
    sig.write_bytes(data[end - size:end])
    subprocess.run(["openssl", "cms", "-verify", "-binary", "-inform", "DER", "-in", sig,
                    "-content", payload, "-nointern", "-certfile", certificate,
                    "-noverify", "-out", os.devnull], check=True)


def stage(args):
    if os.geteuid() == 0 or args.release != RELEASE:
        raise ValueError("Use an unprivileged account and the reviewed kernel release")
    if os.path.lexists(args.output):
        raise FileExistsError(args.output)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as temporary:
        work = Path(temporary)
        result = work / "modules"
        subprocess.run(["bash", BUILDER, args.source, args.headers, result], check=True)
        cert = work / "certificate.pem"
        subprocess.run(["openssl", "x509", "-inform", "DER", "-in", args.certificate,
                        "-out", cert], check=True)
        sums = []
        for name in NAMES:
            module = result / name
            subprocess.run([args.headers / "scripts/sign-file", "sha256", args.key,
                            args.certificate, module], check=True)
            verify(module, cert, work)
            sums.append(f"{hashlib.sha256(module.read_bytes()).hexdigest()}  {name}\n")
        (result / "SHA256SUMS").write_text("".join(sums))
        # A complete, nonempty result wins if another build targets the same name.
        result.rename(args.output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release")
    for arg in ("source", "headers", "key", "certificate", "output"):
        parser.add_argument(arg, type=Path)
    stage(parser.parse_args())
