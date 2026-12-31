import re
import tomllib
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


class PackageTest(unittest.TestCase):
    def test_the_package_asks_for_the_version_the_tests_run_on(self):
        package = tomllib.loads((ROOT / 'pyproject.toml').read_text(encoding='utf-8'))
        pinned = re.findall(r'^[\w-]+==[\w.]+', (ROOT / 'requirements.txt').read_text(encoding='utf-8'), re.MULTILINE)

        self.assertEqual(package['project']['dependencies'], pinned)
