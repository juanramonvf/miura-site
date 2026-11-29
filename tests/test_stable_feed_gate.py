import unittest

from scripts.stable_feed_gate import DEPLOYED, decision


def item(version="1.0.42", sha="a" * 64, installer="https://github.com/juanramonvf/miura-panel/releases/download/v1.0.42/install-spanish-empire-panel-v1.0.42.sh"):
    return {"version": version, "sha256": sha, "installer": installer}


class StableFeedGateTests(unittest.TestCase):
    def test_deployed_feed_url_matches_root_build_artifact(self):
        self.assertEqual(DEPLOYED, "https://miura.srtgateway.ovh/panel-stable.json")

    def test_new_version_triggers_build(self):
        self.assertEqual(decision(item("1.0.43"), item()), "changed")

    def test_identical_feed_does_not_trigger_build(self):
        self.assertEqual(decision(item(), item()), "unchanged")

    def test_same_version_digest_or_url_conflict_fails_closed(self):
        for current in (item(sha="b" * 64), item(installer="https://github.com/juanramonvf/miura-panel/releases/download/v1.0.42/other.sh")):
            with self.assertRaises(ValueError):
                decision(current, item())

    def test_lower_version_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "regression"):
            decision(item("1.0.41"), item("1.0.42"))


if __name__ == "__main__":
    unittest.main()
