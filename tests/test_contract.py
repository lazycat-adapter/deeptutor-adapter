"""Contract tests for deeptutor-adapter (cloud.lazycat.app.deeptutor)."""

from pathlib import Path
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]


class AdapterContractTest(unittest.TestCase):
    def test_required_files_exist(self) -> None:
        required = ['package.yml', 'lzc-manifest.yml', 'lzc-build.yml', 'lazycat-action.yml', 'icon.png', 'content/lazycat-injects/lzc-file-chooser-inject.js']
        for rel in required:
            self.assertTrue((ROOT / rel).is_file(), f"missing {rel}")

    def test_package_and_action_config(self) -> None:
        pkg = yaml.safe_load((ROOT / "package.yml").read_text(encoding="utf-8"))
        self.assertEqual(pkg.get("package"), 'cloud.lazycat.app.deeptutor')
        self.assertTrue(pkg.get("version"))

        cfg = yaml.safe_load((ROOT / "lazycat-action.yml").read_text(encoding="utf-8"))
        self.assertEqual(cfg.get("version"), 2)
        self.assertEqual(cfg["build"]["compat_check"], "strict")
        self.assertEqual(cfg["images"][0]["service"], 'deeptutor')
        self.assertEqual(cfg["images"][0]["delivery"]["mode"], "lazycat")
        self.assertFalse(cfg["stores"]["official"]["create_if_missing"])

    def test_manifest_upgrade_compatibility(self) -> None:
        mf = yaml.safe_load((ROOT / "lzc-manifest.yml").read_text(encoding="utf-8"))
        app = mf.get("application", {})
        self.assertEqual(app.get("subdomain"), 'deeptutor')
        self.assertEqual(bool(app.get("multi_instance", False)), False)
        services = mf.get("services") or {}
        self.assertIn('deeptutor', services)
        self.assertEqual(services['deeptutor'].get("binds") or [], ['/lzcapp/var/data:/app/data', '/lzcapp/var/data/user/workspace:/workspace'])
        self.assertIn('sandbox-runner', services)
        self.assertEqual(services['sandbox-runner'].get("binds") or [], ['/lzcapp/var/data/user/workspace:/workspace', '/lzcapp/var/data/user/workspace/outputs:/workspace/outputs', '/lzcapp/var/data/cli-apps:/app/data/cli-apps'])
        self.assertTrue(len(app.get("injects") or []) >= 1)
        self.assertEqual(mf["services"]["sandbox-runner"]["image"], "registry.lazycat.cloud/medium/rich_lzc/lzc-deeptutor-runner:196cc6263579dad2")


if __name__ == "__main__":
    unittest.main()
