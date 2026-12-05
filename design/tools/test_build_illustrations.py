import re
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import urlparse
import xml.etree.ElementTree as ET

import build_illustrations as build


class AndroidIllustrationExportTest(unittest.TestCase):
    def test_android_generator_copies_the_offline_bundle_without_a_custom_splash(self):
        root = Path(build.ROOT).parent
        subprocess.run(["java", "-Djava.awt.headless=true", "scripts/GenerateSignatureAssets.java"],
                       cwd=root, check=True, stdout=subprocess.DEVNULL)
        res = root / "app/src/main/res"
        aliases = {
            entry.get("name"): entry.text
            for entry in ET.parse(res / "values/illustration_aliases.xml").getroot()
        }
        for name in ("art_welcome", "art_ai", "art_empty_themes"):
            for suffix in ("", "-dark"):
                actual = res / "drawable-nodpi" / f"{name}{suffix.replace('-', '_')}.png"
                source = Path(build.OUT) / "android" / f"{name}{suffix}.png"
                if suffix and source.read_bytes() == (Path(build.OUT) / "android" / f"{name}.png").read_bytes():
                    self.assertFalse(actual.exists(), f"Duplicate Android payload: {actual}")
                    self.assertEqual(f"@drawable/{name}", aliases[f"{name}_dark"])
                    actual = res / "drawable-nodpi" / f"{name}.png"
                self.assertTrue(actual.exists(), f"Missing generated Android illustration: {actual}")
                self.assertEqual(source.read_bytes(), actual.read_bytes())
        for directory in ("drawable", "drawable-night"):
            self.assertFalse((res / directory / "ic_smartype_splash_mark.xml").exists())

    def test_welcome_export_removes_text_and_external_fonts_without_changing_shapes(self):
        source = next(entry[4] for entry in build.SET if entry[0] == "art_welcome")(600)
        exported = build.standalone(source, still_at=7.3, offline=True)
        self.assertNotRegex(exported, r"<text\b|@import|https?://(?!www.w3.org)")
        self.assertEqual(
            re.findall(r"<(?:path|rect|ellipse|circle)\b[^>]*>", source),
            re.findall(r"<(?:path|rect|ellipse|circle)\b[^>]*>", exported),
        )
        self.assertIn("animation-play-state: paused", exported)

    def test_dark_export_retains_the_existing_ink_and_spark_palette(self):
        source = next(entry[4] for entry in build.SET if entry[0] == "art_ai")(600)
        exported = build.standalone(source, dark=True, still_at=3.2, offline=True)
        self.assertIn(build.DARK_VARS, exported)
        self.assertNotIn("@import", exported)

    def test_web_export_keeps_its_live_text_and_existing_font_contract(self):
        source = next(entry[4] for entry in build.SET if entry[0] == "art_welcome")(200)
        exported = build.standalone(source, still_at=7.3)
        self.assertIn("<text", exported)
        self.assertIn(build.FONTS, exported)

    def test_offline_renderer_has_no_font_link_and_blocks_host_resolution(self):
        rendered = {}

        def capture(command, **kwargs):
            page = Path(urlparse(command[-1]).path)
            rendered["page"] = page.read_text()
            rendered["command"] = command
            rendered["home"] = kwargs["env"]["HOME"]
            home = Path(rendered["home"])
            self.assertEqual(0o700, home.stat().st_mode & 0o777)
            self.assertTrue((home / "Library/Caches").is_dir())
            self.assertTrue((home / "Library/Application Support").is_dir())
            self.assertTrue(kwargs["check"])

        with tempfile.TemporaryDirectory() as output:
            with patch.object(build.subprocess, "run", side_effect=capture):
                build.render("<svg></svg>", str(Path(output) / "art.png"), 600, offline=True)

        self.assertNotRegex(rendered["page"], r"<link\b|@import|https?://")
        for flag in ("--disable-background-networking", "--no-first-run",
                     "--host-resolver-rules=MAP * ~NOTFOUND", "--no-crashpad",
                     "--disable-breakpad", "--use-mock-keychain"):
            self.assertIn(flag, rendered["command"])
        self.assertTrue(any(flag.startswith("--user-data-dir=") for flag in rendered["command"]))
        self.assertFalse(Path(rendered["home"]).exists())


if __name__ == "__main__":
    unittest.main()
