# SPDX-License-Identifier: GPL-3.0-only

import unittest
from unittest.mock import MagicMock, patch

from kodi_addon_checker.addons.Repository import Repository
from kodi_addon_checker.check_addon import start
from kodi_addon_checker.common import load_plugins
from kodi_addon_checker.config import Config
from kodi_addon_checker.reporter import ReportManager


class Args():
    PR = False
    allow_folder_id_mismatch = False
    branch = "krypton"


class TestCheckAddon(unittest.TestCase):
    """Integration tests for Start function present in check_addon.py"""

    def setUp(self):
        self.path = "script.test/"
        load_plugins()
        self.config = Config(self.path)
        ReportManager.enable(["array"])
        self.args = Args()
        self.args.skip_dependency_checks = False

    def test_start(self):
        empty_repo = MagicMock(spec=Repository)
        empty_repo.find.return_value = None
        empty_repo.rdepends.return_value = []

        reporter = ReportManager.getEnabledReporters()[0]
        with patch.object(reporter, "reports", []), patch("kodi_addon_checker.check_url.check_url"):
            start(self.path, self.args, {self.args.branch: empty_repo}, self.config)
            records = {str(record).lower() for record in reporter.reports}

        expected = [
            "INFO: Checking add-on script.test",
            "INFO: Created by mzfr",
            "INFO: This is a new addon",
            "INFO: Image icon exists",
            "INFO: icon dimensions are fine 256x256",
            "INFO: Image fanart exists",
        ]
        for message in expected:
            self.assertIn(message.lower(), records)

        # Check the warning without tying it to the fixture's exact line count.
        warning = "WARN: Complex entry point. Check: main.py |".lower()
        self.assertTrue(any(record.startswith(warning) for record in records), warning)
