"""Integration contract copied into the AMP candidate and run by its own CI."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import collect


class CollectorTextInputs(unittest.TestCase):
    def test_plain_and_windows_utf8_inputs_report_the_same_backup(self):
        for config_encoding in ("utf-8", "utf-8-sig"):
            for marker_encoding in ("utf-8", "utf-8-sig"):
                with (
                    self.subTest(config=config_encoding, marker=marker_encoding),
                    TemporaryDirectory() as folder,
                ):
                    root = Path(folder)
                    marker = root / "backup.txt"
                    marker.write_text("1700000000\n", encoding=marker_encoding)
                    config = root / "config.json"
                    config.write_text(
                        json.dumps({"datastore": folder, "shards": {}, "backupTimestampFile": str(marker)}),
                        encoding=config_encoding,
                    )
                    with (
                        patch.object(
                            sys, "argv", ["collect.py", "--config", str(config), "--output", folder]
                        ),
                        patch.object(collect, "capacity", return_value={"totalBytes": 100, "usedBytes": 40}),
                        patch.object(collect.time, "time", return_value=1700000100),
                    ):
                        collect.main()
                    self.assertEqual(
                        json.loads((root / "storage.json").read_text())["lastBackupAt"], 1700000000
                    )
