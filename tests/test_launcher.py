import io
import json
import unittest
from unittest.mock import patch, MagicMock

from src.jsi import launcher
from src.jsi.extraction import extract_candidate


class LauncherTests(unittest.TestCase):
    def test_reuse_existing_india_server(self):
        with (
            patch.object(launcher, "ready", return_value=True),
            patch.object(launcher.webbrowser, "open") as browser,
            patch.object(launcher.subprocess, "Popen") as spawn,
        ):
            self.assertEqual(launcher.main(), 0)
            browser.assert_called_once_with(launcher.URL)
            spawn.assert_not_called()

    def test_foreign_market_is_not_a_ready_india_product(self):
        response = MagicMock()
        response.__enter__.return_value = io.BytesIO(
            json.dumps({"product": "RoleRadar", "market": "all"}).encode()
        )
        with patch.object(launcher, "urlopen", return_value=response):
            self.assertFalse(launcher.ready())

    def test_port_conflict_does_not_launch_another_server(self):
        socket = MagicMock()
        socket.__enter__.return_value.connect_ex.return_value = 0
        with (
            patch.object(launcher, "ready", return_value=False),
            patch.object(launcher.socket, "socket", return_value=socket),
            patch.object(launcher.subprocess, "Popen") as spawn,
        ):
            self.assertEqual(launcher.main(), 1)
            spawn.assert_not_called()

    def test_optional_skill_is_preferred_not_negated(self):
        mention = extract_candidate("Python is optional.")[0]
        self.assertEqual(mention["requirement_class"], "preferred")
        self.assertFalse(mention["negated"])
