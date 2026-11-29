from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PagesWorkflowContractTests(unittest.TestCase):
    def test_deploy_evaluates_after_skipped_optional_gate_but_only_for_successful_main_push(self):
        workflow = (ROOT / ".github/workflows/pages.yml").read_text(encoding="utf-8")
        deploy = re.search(r"(?ms)^  deploy:\n(?P<body>.*?)(?=^\S|\Z)", workflow)
        self.assertIsNotNone(deploy, "No se encuentra el job deploy")
        body = deploy.group("body")
        self.assertIn("needs: build", body)
        condition = re.search(r"(?m)^    if: (.+)$", body)
        self.assertIsNotNone(condition, "deploy debe declarar su condición explícitamente")
        self.assertEqual(
            condition.group(1),
            "always() && needs.build.result == 'success' && github.event_name != 'pull_request' && github.ref == 'refs/heads/main'",
        )


if __name__ == "__main__":
    unittest.main()
