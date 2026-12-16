"""Regression controls for the release app checks, runnable without Xcode."""
import plistlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from verify_ventura_app import STARTER, check_app, check_slice

BUILD = "      cmd LC_BUILD_VERSION\n platform MACOS\n    minos 13.0\n      sdk 26.5\n"


class VenturaTests(unittest.TestCase):
    def test_sdk_may_be_newer_than_ventura(self):
        check_slice(BUILD, "arm64")

    def test_rejects_patch_bump_new_os_and_missing_or_ambiguous_metadata(self):
        for output in (BUILD.replace("13.0", "13.0.1"), BUILD.replace("13.0", "14.0"),
                       BUILD.replace("MACOS", "IOS"), "", BUILD + BUILD):
            with self.subTest(output=output), self.assertRaises(ValueError):
                check_slice(output, "arm64")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.app = Path(tmp.name) / "Sorrelgate.app"
        contents = self.app / "Contents"
        self.exe = contents / "MacOS/Sorrelgate"
        self.exe.parent.mkdir(parents=True)
        self.exe.touch(mode=0o755)
        self.plist = contents / "Info.plist"
        self.info = {"CFBundleIdentifier": "com.sorrelgate.app", "CFBundleExecutable": "Sorrelgate",
                     "LSMinimumSystemVersion": "13.0"}
        self.plist.write_bytes(plistlib.dumps(self.info))
        self.catalog = contents / "Resources/Sorrelgate_SorrelgateCore.bundle/Contents/Resources" / STARTER
        self.catalog.parent.mkdir(parents=True)
        source = Path(__file__).resolve().parents[1] / "Sources/SorrelgateCore/Resources"
        self.catalog.write_bytes((source / STARTER).read_bytes())

    def test_validates_both_slices_and_requires_intact_resource(self):
        with patch("verify_ventura_app.subprocess.run") as lipo, \
             patch("verify_ventura_app.subprocess.check_output", return_value=BUILD) as vtool:
            check_app(self.app)
            lipo.assert_called_once_with(["lipo", self.exe, "-verify_arch", "arm64", "x86_64"], check=True)
            self.assertEqual([call.args[0][-2] for call in vtool.call_args_list], ["arm64", "x86_64"])
            self.catalog.write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "catalog"):
                check_app(self.app)

    def test_rejects_intel_only_version_bump(self):
        with patch("verify_ventura_app.subprocess.run"), \
             patch("verify_ventura_app.subprocess.check_output",
                   side_effect=[BUILD, BUILD.replace("13.0", "14.0")]):
            with self.assertRaisesRegex(ValueError, "x86_64"):
                check_app(self.app)

    def test_rejects_architecture_override(self):
        self.info["LSMinimumSystemVersionByArchitecture"] = {"arm64": "14.0"}
        self.plist.write_bytes(plistlib.dumps(self.info))
        with patch("verify_ventura_app.subprocess.run"), self.assertRaisesRegex(ValueError, "override"):
            check_app(self.app)

    def test_rejects_lost_executable_permission(self):
        self.exe.chmod(0o644)
        with self.assertRaisesRegex(ValueError, "non-executable"):
            check_app(self.app)


if __name__ == "__main__":
    unittest.main(verbosity=2)
