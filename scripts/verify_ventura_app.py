#!/usr/bin/env python3
"""Check the universal Release app with the macOS build host's own tools."""
import os
import plistlib
import subprocess
import sys
from pathlib import Path

ARCHS = ("arm64", "x86_64")
MINIMUM = "13.0"
STARTER = Path("CA_SELLER_SIDE_STARTER.json")


def check_slice(output, arch):
    # A substring check for "minos 13.0" also matches 13.0.1.
    fields = [line.split() for line in output.splitlines()]
    platforms = [row[1:] for row in fields if row[:1] == ["platform"]]
    versions = [row[1:] for row in fields if row[:1] == ["minos"]]
    if platforms != [["MACOS"]] or versions != [[MINIMUM]]:
        raise ValueError(f"{arch}: expected macOS {MINIMUM}, got {platforms} {versions}")


def check_app(app):
    contents = app / "Contents"
    info = plistlib.loads((contents / "Info.plist").read_bytes())
    required = {
        "CFBundleIdentifier": "com.sorrelgate.app",
        "CFBundleExecutable": "Sorrelgate",
        "LSMinimumSystemVersion": MINIMUM,
    }
    for key, expected in required.items():
        if info.get(key) != expected:
            raise ValueError(f"{key}: expected {expected}, got {info.get(key)!r}")
    overrides = info.get("LSMinimumSystemVersionByArchitecture", {})
    exe = contents / "MacOS/Sorrelgate"
    if not exe.is_file() or not os.access(exe, os.X_OK):
        raise ValueError("Missing or non-executable Sorrelgate binary")
    subprocess.run(["lipo", exe, "-verify_arch", *ARCHS], check=True)
    for arch in ARCHS:
        if overrides.get(arch, MINIMUM) != MINIMUM:
            raise ValueError(f"{arch}: unexpected deployment override")
        output = subprocess.check_output(["vtool", "-show-build", "-arch", arch, exe], text=True)
        check_slice(output, arch)
        print(f"VENTURA_DEPLOYMENT_PASS arch={arch} minos={MINIMUM}")

    # Bundle.module looks here only when a transaction needs the starter.
    resources = contents / "Resources/Sorrelgate_SorrelgateCore.bundle/Contents/Resources"
    source = Path(__file__).resolve().parents[1] / "Sources/SorrelgateCore/Resources"
    if (resources / STARTER).read_bytes() != (source / STARTER).read_bytes():
        raise ValueError("Packaged starter checklist differs from the tested catalog")
    print("VENTURA_STARTER_RESOURCE_PASS")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: verify_ventura_app.py PATH_TO_Sorrelgate.app")
    check_app(Path(sys.argv[1]))
