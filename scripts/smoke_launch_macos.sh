#!/bin/bash
# Developer/CI check. Never change Gatekeeper or the downloaded file's quarantine.
set -euo pipefail
app="${1:?Provide macOS Sorrelgate.app path}"
test "$(uname -s)" = "Darwin"
test -x "$app/Contents/MacOS/Sorrelgate"
echo "MAC_LAUNCH_SMOKE_HOST=$(sw_vers -productVersion) arch=$(uname -m)"
exec swift "$(dirname "$0")/smoke_launch_macos.swift" "$app"
