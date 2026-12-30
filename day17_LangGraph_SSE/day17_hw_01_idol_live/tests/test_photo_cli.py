import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.agents import photo


class PhotoCliDiscoveryTest(unittest.TestCase):
    def test_vscode_codex_is_used_when_not_on_path(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            profiles = root / "data" / "profiles"
            profiles.mkdir(parents=True)
            (profiles / "idol.png").write_bytes(b"profile")
            cli = root / ".vscode/extensions/openai.chatgpt-test/bin/macos-aarch64/codex"
            cli.parent.mkdir(parents=True)
            cli.write_text("#!/bin/sh\nexit 1\n")
            cli.chmod(0o755)
            with (
                patch.object(photo, "DATA_DIR", root / "data"),
                patch.object(Path, "home", return_value=root),
                patch.object(photo.shutil, "which", return_value=None),
                patch("platform.system", return_value="Darwin"),
                patch("platform.machine", return_value="arm64"),
            ):
                with self.assertRaisesRegex(photo.PhotoError, "사진 생성 프로그램 실행에 실패했습니다"):
                    photo.generate_photo("idol.png", "look", "사진")


if __name__ == "__main__":
    unittest.main()
