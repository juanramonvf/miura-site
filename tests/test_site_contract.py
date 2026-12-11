from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"


class SiteContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.home = (DIST / "index.html").read_text(encoding="utf-8")
        cls.panel = (DIST / "panel/index.html").read_text(encoding="utf-8")
        cls.help = (DIST / "help/index.html").read_text(encoding="utf-8")
        cls.news = (DIST / "news/index.html").read_text(encoding="utf-8")

    def test_legacy_help_alias_redirects_to_migrated_help(self):
        alias = (DIST / "help.html").read_text(encoding="utf-8")
        self.assertIn("location.replace", alias)
        self.assertIn("location.hash", alias)
        self.assertIn("/help/", alias)

    def test_legacy_news_alias_redirects_to_migrated_news(self):
        alias = (DIST / "news.html").read_text(encoding="utf-8")
        self.assertIn("location.replace", alias)
        self.assertIn("/news/", alias)

    def test_help_migrates_operational_topics_and_anchors(self):
        for anchor in ("actualizaciones", "ssh", "docker", "https", "recuperacion"):
            self.assertRegex(self.help, rf'id=["\']{anchor}["\']')
        for term in ("instalador", "solo lectura", "SHA-256", "copias de seguridad"):
            self.assertIn(term.lower(), self.help.lower())

    def test_v1047_help_explains_network_access_login_and_safe_purge(self):
        for term in ("WireGuard", "ZeroTier", "Tailscale", "inicia sesión", "/configuracion", "--purge-data"):
            self.assertIn(term.lower(), self.help.lower())

    def test_install_snippet_isolated_shell_flags_in_subshell(self):
        command = re.search(
            r'<code id="install-command">(.*?)</code>', self.panel, re.DOTALL
        ).group(1)
        self.assertTrue(command.lstrip().startswith("("))
        self.assertTrue(command.rstrip().endswith(")"))
        self.assertIn("set -eu", command)

    def test_product_screenshots_are_real_assets_linked_from_panel_page(self):
        for name in ("panel-desktop.png", "panel-tablet.png"):
            image = ROOT / "assets/screenshots" / name
            self.assertTrue(image.is_file(), f"Falta captura: {image}")
            self.assertGreater(image.stat().st_size, 4096)
            self.assertIn(name, self.panel)

    def test_stable_download_is_manifest_driven_and_secure(self):
        self.assertRegex(self.panel, r"v\d+\.\d+\.\d+")
        self.assertIn("https://github.com/juanramonvf/miura-panel/releases/download/", self.panel)
        self.assertIn("SHA-256", self.panel)
        self.assertNotIn("203.0.113.", self.panel)

    def test_one_command_installs_from_live_manifest_and_manual_download_is_secondary(self):
        self.assertIn('id="install-command"', self.panel)
        self.assertIn('id="copy-install-command"', self.panel)
        self.assertIn("Copiar comando", self.panel)
        self.assertIn("updates/stable.json", self.panel)
        self.assertIn("sha256sum --check", self.panel)
        self.assertIn("sudo bash", self.panel)
        self.assertIn("--normal", self.panel)
        self.assertIn("Descarga manual", self.panel)
        self.assertIn("<details", self.panel)

    def test_legacy_text_manual_is_migrated_and_uses_the_stable_feed_data(self):
        manual = (DIST / "README.txt").read_text(encoding="utf-8")
        self.assertTrue(manual.startswith("MIURA PANEL — AYUDA OFICIAL"))
        self.assertIn("https://miura.srtgateway.ovh/help/", manual)
        self.assertIn("https://github.com/juanramonvf/miura-panel/releases/download/", manual)
        self.assertIn("inicia sesión", manual)
        self.assertIn("--purge-data", manual)
        self.assertNotIn("sep.mundopeke.es", manual)

    def test_only_existing_products_are_listed(self):
        self.assertIn("Miura Panel", self.home)
        self.assertNotRegex(self.home, r"Coming soon|Próximamente|Invented app")
        self.assertEqual(len(re.findall(r'class="card app-card"', self.home)), 1)

    def test_pages_workflow_pins_verified_actions_and_refreshes_feed(self):
        workflow = (ROOT / ".github/workflows/pages.yml").read_text(encoding="utf-8")
        self.assertIn("actions/upload-pages-artifact@7b1f4a764d45c48632c6b24a0339c27f5614fb0b", workflow)
        self.assertIn("actions/deploy-pages@cd2ce8fcbc39b97be8ca5fce6e763baed58fa128", workflow)
        self.assertIn("7,22,37,52 * * * *", workflow)
        self.assertIn("github.event_name == 'workflow_dispatch'", workflow)
        self.assertIn("github.event_name != 'workflow_dispatch'", workflow)


if __name__ == "__main__":
    unittest.main()
