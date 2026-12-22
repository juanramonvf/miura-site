import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from scripts.build import install_command


class InstallCommandTests(unittest.TestCase):
    def run_command(self, expected_sha):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            fixture_dir = root / "fixtures"
            bin_dir = root / "bin"
            fixture_dir.mkdir()
            bin_dir.mkdir()
            installer = fixture_dir / "installer.sh"
            installer.write_text("#!/bin/sh\\nprintf 'safe fixture\\n'\\n", encoding="utf-8")
            digest = hashlib.sha256(installer.read_bytes()).hexdigest()
            manifest = {
                "version": "9.8.7",
                "installer": "https://github.com/juanramonvf/miura-panel/releases/download/v9.8.7/install-spanish-empire-panel-v9.8.7.sh",
                "sha256": expected_sha or digest,
            }
            (fixture_dir / "stable.json").write_text(json.dumps(manifest), encoding="utf-8")
            curl = bin_dir / "curl"
            curl.write_text("""#!/bin/sh
set -eu
url=
output=
while [ "$#" -gt 0 ]; do
  if [ "$1" = "-o" ]; then
    output=$2
    shift 2
  else
    url=$1
    shift
  fi
done
case "$url" in
  */updates/stable.json) cp "$FIXTURE_DIR/stable.json" "$output" ;;
  https://github.com/juanramonvf/miura-panel/releases/download/*) cp "$FIXTURE_DIR/installer.sh" "$output" ;;
  *) exit 9 ;;
esac
""", encoding="utf-8")
            curl.chmod(0o755)
            sudo = bin_dir / "sudo"
            sudo.write_text("""#!/bin/sh
printf '%s\\n' "$*" > "$SUDO_CAPTURE"
""", encoding="utf-8")
            sudo.chmod(0o755)
            env = os.environ.copy()
            env.update({
                "PATH": f"{bin_dir}:{env['PATH']}",
                "FIXTURE_DIR": str(fixture_dir),
                "SUDO_CAPTURE": str(root / "sudo-args"),
            })
            syntax = subprocess.run(["bash", "-n"], input=install_command(), text=True, capture_output=True)
            self.assertEqual(syntax.returncode, 0, syntax.stderr)
            result = subprocess.run(["bash"], input=install_command(), text=True, capture_output=True, env=env)
            capture = root / "sudo-args"
            return result, capture.read_text(encoding="utf-8").strip() if capture.exists() else None

    def test_command_checks_manifest_and_passes_normal_mode_to_sudo(self):
        result, captured = self.run_command(None)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(captured.startswith("bash "))
        self.assertTrue(captured.endswith("/miura-panel-installer.sh --normal"))

    def test_both_downloads_restrict_redirects_to_https(self):
        command = install_command()
        self.assertEqual(command.count("--proto-redir '=https'"), 2)
        self.assertIn(
            "--location --proto '=https' --proto-redir '=https' --tlsv1.2 \"$installer\"",
            command,
        )

    def test_hash_mismatch_stops_before_sudo(self):
        result, captured = self.run_command("0" * 64)
        self.assertNotEqual(result.returncode, 0)
        self.assertIsNone(captured)


if __name__ == "__main__":
    unittest.main()
