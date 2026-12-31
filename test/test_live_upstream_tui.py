"""Driver regressions, not a substitute for a real live upstream run."""

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
with patch.dict(os.environ, {
    "DSH_COMPAT_MAC_AUDIT": "0",
    "DSH_COMPAT_PAIR": "validated",
    "DSH_COMPAT_BIN": "/unused/bin.js",
    "DSH_COMPAT_HOME": "/unused/home",
    "DSH_COMPAT_CWD": "/unused/home/profile",
}):
    spec = importlib.util.spec_from_file_location("live_upstream_tui", ROOT / "scripts/live-upstream-tui.py")
    driver = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(driver)


class DriverTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name).resolve()
        self.harness = self.home / "harness"
        self.tui = self.home / "tui"
        self.plugin = self.home / "plugin"
        self.cwd = self.home / "profile"
        self.cwd.mkdir()
        for path, name, version in (
            (self.harness / "apps/cli/package.json", "@deepseek-ai/dsh", "0.2.1-rc.5"),
            (self.tui / "package.json", "@deepseek-harness-tui/dsh-tui", "0.18.0"),
            (self.plugin / "package.json", "dsh-session-cleanup", "0.3.0-beta.1"),
        ):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({"name": name, "version": version}))
        self.workspace = self.home / "workspace.json"
        self.workspace.write_text("profile must not change")
        self.proj = self.home / "proj"
        self.proj.mkdir()
        self.patcher = patch.multiple(driver, ROOT=self.plugin, HOME=str(self.home), CWD=str(self.cwd),
                                      DSH=self.home / ".dsh",
                                      HARNESS=str(self.harness), TUI_ROOT=str(self.tui),
                                      BIN=str(self.harness / "apps/cli/lib/bin.js"),
                                      WORKSPACE=self.workspace, PROJ=self.proj, LOG=self.home / "logs")
        self.patcher.start()
        self.addCleanup(self.patcher.stop)
        self.heads = {str(self.harness): driver.EXPECTED_HARNESS_HEAD,
                      str(self.tui): driver.EXPECTED_TUI_HEAD}
        self.git = patch.object(driver, "git_head", side_effect=lambda root: self.heads[root])
        self.git.start()
        self.addCleanup(self.git.stop)
        self.report = driver.Report()

    def test_blocked_receipt_stops_without_false_pass(self):
        events = [{"event": "after-delete", "operation": "renameSync", "exists": False}]
        with patch.object(driver.trash_audit, "receipt", return_value=("BLOCKED", "privacy")):
            with self.assertRaises(SystemExit) as stopped:
                driver.audit_move(self.report, "quit", {}, [], events)
        self.assertEqual(stopped.exception.code, 2)
        data = json.loads((driver.LOG / "live-full.json").read_text())
        self.assertEqual((data["failed"], data["skipped"]), (0, 1))
        self.assertEqual(data["assertions"][-1]["status"], "BLOCKED")

    def test_quit_rejects_permanent_delete_even_with_receipt(self):
        events = [{"event": "after-delete", "operation": "rmSync", "exists": False}]
        with self.assertRaises(SystemExit) as stopped:
            driver.audit_move(self.report, "quit", {}, [], events)
        self.assertEqual(stopped.exception.code, 1)
        self.assertEqual(self.report.rows[-1]["name"], "quit-providers")

    def test_persisted_cancel_and_denial_sequence(self):
        sessions = self.home / "sessions"
        target = sessions / "project" / "old"
        target.mkdir(parents=True)
        (target / "log.jsonl").write_text("history")
        (self.proj / "old.json").write_text("{}")
        trace = self.home / "deny.jsonl"
        row = {"path": str(self.cwd), "sessionIds": ["old"]}
        data = {"global": {"pinnedSessionIds": ["old"], "archivedSessionIds": ["old"]},
                "tables": {"workspaces": {"here": row}}}
        self.workspace.write_text(json.dumps(data))
        host = Mock()
        host.text.return_value = "Delete this session and start a new one?"
        host.seen.return_value = False
        host.wait_exit.return_value = 0

        def publish(line):
            if line == "previous session could not be deleted":
                row["sessionIds"].append("new")
                self.workspace.write_text(json.dumps(data))
                trace.write_text("".join(json.dumps({"event": event, "operation": "renameSync",
                    "exists": True, "target": str(target), "ids": row["sessionIds"]}) + "\n"
                    for event in ("before-delete", "after-delete")))

        host.wait.side_effect = lambda line, timeout: publish(line) or True
        with patch.multiple(driver, DENY_TRACE=trace, SESSIONS=sessions), patch.object(
                driver, "Tui", return_value=host) as launch:
            driver.audit_denial(self.report, "old", [target])
        launch.assert_called_once_with(["--resume", "old"], observe_deletions=[target], deny=True)
        self.assertEqual(self.report.rows[-1]["name"], "deny-preserved")
        host.close.assert_called_once()

    def test_log_digest_ignores_transient_publication_files(self):
        sessions = self.home / "sessions"
        directory = sessions / "project" / "doomed"
        directory.mkdir(parents=True)
        durable = directory / "session.v4.jsonl.zstd"
        durable.write_bytes(b"durable history")
        temporary = directory / "session.v4.jsonl.zstd.nonce.tmp"
        temporary.write_bytes(b"unpublished history")
        with patch.object(driver, "SESSIONS", sessions):
            self.assertEqual(driver.log_files("doomed"), [durable])
            digest = driver.log_digest("doomed")
            temporary.unlink()
            self.assertEqual(driver.log_digest("doomed"), digest)
            durable.write_bytes(b"changed durable history")
            self.assertNotEqual(driver.log_digest("doomed"), digest)

    def assert_preflight_refuses(self, assertion):
        with patch.object(driver, "Tui") as host, patch.object(driver, "set_lists") as mutate:
            with self.assertRaises(SystemExit):
                driver.main()
        host.assert_not_called()
        mutate.assert_not_called()
        self.assertEqual(self.workspace.read_text(), "profile must not change")
        report = json.loads((driver.LOG / "live-full.json").read_text())
        self.assertEqual(report["assertions"][-1]["name"], assertion)
        self.assertEqual(report["failed"], 1)

    def test_both_source_roots_are_required_before_profile_changes(self):
        for missing in ("HARNESS", "TUI_ROOT"):
            with self.subTest(missing=missing), patch.object(driver, missing, ""):
                self.assert_preflight_refuses("source-roots")

    def test_other_commits_are_refused_even_with_matching_versions(self):
        for name, root in (("harness", self.harness), ("tui", self.tui)):
            with self.subTest(name=name), patch.dict(self.heads, {str(root): "a" * 40}):
                self.assert_preflight_refuses(f"{name}-commit")

    def test_unreadable_checkout_is_refused(self):
        with patch.dict(self.heads, {str(self.harness): ""}):
            self.assert_preflight_refuses("harness-commit")

    def test_wrong_source_versions_are_refused(self):
        for path in (self.harness / "apps/cli/package.json", self.tui / "package.json"):
            original = path.read_text()
            with self.subTest(path=path):
                path.write_text('{"version":"wrong"}')
                self.assert_preflight_refuses("source-versions")
            path.write_text(original)

    def test_host_path_prefix_is_not_checkout_identity(self):
        with patch.object(driver, "BIN", str(self.harness) + "-other/apps/cli/lib/bin.js"):
            self.assert_preflight_refuses("host-checkout")

    def test_expected_sources_pass_and_record_heads(self):
        driver.validate_sources(self.report)
        self.assertTrue(all(row["ok"] for row in self.report.rows))
        self.assertEqual(self.report.provenance, {
            "harnessHead": driver.EXPECTED_HARNESS_HEAD, "tuiHead": driver.EXPECTED_TUI_HEAD,
        })

    def test_new_line_pairs_check_exact_sources_and_reject_the_other_commit(self):
        candidate_sha = "fb0b5325be7704fbdd09a7d7d8d642fca4d42f77"
        merged_sha = "e7336a62030064daa2e4593f0ec7311c9c362b71"
        for pair, expected_tui, other_tui in (
            ("candidate-022", candidate_sha, merged_sha),
            ("merged-022", merged_sha, candidate_sha),
        ):
            with patch.dict(os.environ, {
                "DSH_COMPAT_PAIR": pair,
                "DSH_COMPAT_LOG": str(self.home / "pair-logs"),
                "DSH_COMPAT_BIN": str(self.harness / "apps/cli/lib/bin.js"),
                "DSH_COMPAT_HOME": str(self.home), "DSH_COMPAT_CWD": str(self.cwd),
                "DSH_COMPAT_HARNESS_ROOT": str(self.harness), "DSH_COMPAT_TUI_ROOT": str(self.tui),
            }):
                spec = importlib.util.spec_from_file_location("candidate_driver", ROOT / "scripts/live-upstream-tui.py")
                candidate = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(candidate)
            self.assertEqual(candidate.EXPECTED_HARNESS_HEAD, "66491b05e3f05ad35bcdd4f6cd7ed26041d9e3db")
            self.assertEqual(candidate.EXPECTED_TUI_HEAD, expected_tui)
            (self.harness / "apps/cli/package.json").write_text('{"version":"0.2.1-rc.5"}')
            heads = {str(self.harness): candidate.EXPECTED_HARNESS_HEAD,
                     str(self.tui): candidate.EXPECTED_TUI_HEAD}
            with patch.object(candidate, "git_head", side_effect=lambda root: heads[root]):
                # Correct SHAs alone cannot bless a version mismatch.
                with self.assertRaises(SystemExit):
                    candidate.validate_sources(candidate.Report())
                (self.harness / "apps/cli/package.json").write_text('{"version":"0.2.2-rc.1"}')
                report = candidate.Report()
                candidate.validate_sources(report)
                self.assertTrue(all(row["ok"] for row in report.rows))
                heads[str(self.tui)] = other_tui
                with self.assertRaises(SystemExit):
                    candidate.validate_sources(candidate.Report())

    def test_released_019_pair_checks_published_sources(self):
        published = "224f847d02c2157f43862d2792cf9d7459222f4c"
        with patch.dict(os.environ, {
            "DSH_COMPAT_PAIR": "released-019",
            "DSH_COMPAT_LOG": str(self.home / "pair-logs"),
            "DSH_COMPAT_BIN": str(self.harness / "apps/cli/lib/bin.js"),
            "DSH_COMPAT_HOME": str(self.home), "DSH_COMPAT_CWD": str(self.cwd),
            "DSH_COMPAT_HARNESS_ROOT": str(self.harness), "DSH_COMPAT_TUI_ROOT": str(self.tui),
        }):
            spec = importlib.util.spec_from_file_location("released_driver", ROOT / "scripts/live-upstream-tui.py")
            released = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(released)
        self.assertEqual(released.EXPECTED_HARNESS_HEAD, "66491b05e3f05ad35bcdd4f6cd7ed26041d9e3db")
        self.assertEqual(released.EXPECTED_TUI_HEAD, published)
        heads = {str(self.harness): released.EXPECTED_HARNESS_HEAD, str(self.tui): published}
        with patch.object(released, "git_head", side_effect=lambda root: heads[root]):
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())
            (self.harness / "apps/cli/package.json").write_text('{"name":"@deepseek-ai/dsh","version":"0.2.2-rc.1"}')
            (self.tui / "package.json").write_text('{"name":"@deepseek-harness-tui/dsh-tui","version":"0.19.0"}')
            report = released.Report()
            released.validate_sources(report)
            self.assertTrue(all(row["ok"] for row in report.rows))
            heads[str(self.tui)] = "e7336a62030064daa2e4593f0ec7311c9c362b71"
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())

    def test_released_020_pair_checks_published_sources(self):
        published = "8958f08e3ba09a3db37d35c490d9589c114e7136"
        previous_tui = "224f847d02c2157f43862d2792cf9d7459222f4c"
        previous_harness = "66491b05e3f05ad35bcdd4f6cd7ed26041d9e3db"
        with patch.dict(os.environ, {
            "DSH_COMPAT_PAIR": "released-020",
            "DSH_COMPAT_LOG": str(self.home / "pair-logs"),
            "DSH_COMPAT_BIN": str(self.harness / "apps/cli/lib/bin.js"),
            "DSH_COMPAT_HOME": str(self.home), "DSH_COMPAT_CWD": str(self.cwd),
            "DSH_COMPAT_HARNESS_ROOT": str(self.harness), "DSH_COMPAT_TUI_ROOT": str(self.tui),
        }):
            spec = importlib.util.spec_from_file_location("released_020_driver", ROOT / "scripts/live-upstream-tui.py")
            released = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(released)
        self.assertEqual(released.EXPECTED_HARNESS_HEAD, "ddac96760b6edf8fa0fe17cbdcf0b512f4c12b2c")
        self.assertEqual(released.EXPECTED_TUI_HEAD, published)
        heads = {str(self.harness): released.EXPECTED_HARNESS_HEAD, str(self.tui): published}
        with patch.object(released, "git_head", side_effect=lambda root: heads[root]):
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())
            (self.harness / "apps/cli/package.json").write_text('{"name":"@deepseek-ai/dsh","version":"0.2.2-rc.2"}')
            (self.tui / "package.json").write_text('{"name":"@deepseek-harness-tui/dsh-tui","version":"0.20.0"}')
            report = released.Report()
            released.validate_sources(report)
            self.assertTrue(all(row["ok"] for row in report.rows))
            heads[str(self.tui)] = previous_tui
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())
            heads[str(self.tui)] = published
            heads[str(self.harness)] = previous_harness
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())

    def test_released_021_pair_checks_published_sources(self):
        published = "9f3928c80da3c384eeae15a13159dcddb2475f54"
        previous_tui = "8958f08e3ba09a3db37d35c490d9589c114e7136"
        previous_harness = "ddac96760b6edf8fa0fe17cbdcf0b512f4c12b2c"
        with patch.dict(os.environ, {
            "DSH_COMPAT_PAIR": "released-021",
            "DSH_COMPAT_LOG": str(self.home / "pair-logs"),
            "DSH_COMPAT_BIN": str(self.harness / "apps/cli/lib/bin.js"),
            "DSH_COMPAT_HOME": str(self.home), "DSH_COMPAT_CWD": str(self.cwd),
            "DSH_COMPAT_HARNESS_ROOT": str(self.harness), "DSH_COMPAT_TUI_ROOT": str(self.tui),
        }):
            spec = importlib.util.spec_from_file_location("released_021_driver", ROOT / "scripts/live-upstream-tui.py")
            released = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(released)
        self.assertEqual(released.EXPECTED_HARNESS_HEAD, "38a6a5c965aa99ab525161efb7cc5cf1fe62fced")
        self.assertEqual(released.EXPECTED_TUI_HEAD, published)
        heads = {str(self.harness): released.EXPECTED_HARNESS_HEAD, str(self.tui): published}
        with patch.object(released, "git_head", side_effect=lambda root: heads[root]):
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())
            (self.harness / "apps/cli/package.json").write_text('{"name":"@deepseek-ai/dsh","version":"0.2.2-rc.3"}')
            (self.tui / "package.json").write_text('{"name":"@deepseek-harness-tui/dsh-tui","version":"0.20.1"}')
            report = released.Report()
            released.validate_sources(report)
            self.assertTrue(all(row["ok"] for row in report.rows))
            heads[str(self.tui)] = previous_tui
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())
            heads[str(self.tui)] = published
            heads[str(self.harness)] = previous_harness
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())

    def test_released_022_pair_checks_published_sources(self):
        published = "55b33aea793f34e3cab48a5579f3e7595031e72e"
        previous_tui = "9f3928c80da3c384eeae15a13159dcddb2475f54"
        previous_harness = "38a6a5c965aa99ab525161efb7cc5cf1fe62fced"
        with patch.dict(os.environ, {
            "DSH_COMPAT_PAIR": "released-022",
            "DSH_COMPAT_LOG": str(self.home / "pair-logs"),
            "DSH_COMPAT_BIN": str(self.harness / "apps/cli/lib/bin.js"),
            "DSH_COMPAT_HOME": str(self.home), "DSH_COMPAT_CWD": str(self.cwd),
            "DSH_COMPAT_HARNESS_ROOT": str(self.harness), "DSH_COMPAT_TUI_ROOT": str(self.tui),
        }):
            spec = importlib.util.spec_from_file_location("released_022_driver", ROOT / "scripts/live-upstream-tui.py")
            released = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(released)
        self.assertEqual(released.EXPECTED_HARNESS_HEAD, "9c2670d3bce5275e0d1610272958121af87787bb")
        self.assertEqual(released.EXPECTED_TUI_HEAD, published)
        heads = {str(self.harness): released.EXPECTED_HARNESS_HEAD, str(self.tui): published}
        with patch.object(released, "git_head", side_effect=lambda root: heads[root]):
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())
            (self.harness / "apps/cli/package.json").write_text('{"name":"@deepseek-ai/dsh","version":"0.2.2-rc.5"}')
            (self.tui / "package.json").write_text('{"name":"@deepseek-harness-tui/dsh-tui","version":"0.20.2"}')
            report = released.Report()
            released.validate_sources(report)
            self.assertTrue(all(row["ok"] for row in report.rows))
            heads[str(self.tui)] = previous_tui
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())
            heads[str(self.tui)] = published
            heads[str(self.harness)] = previous_harness
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())

    def test_released_023_pair_checks_published_sources(self):
        published = "3c94e1d92ef5f10190d27b93fb4bd2dc6665e811"
        previous_tui = "55b33aea793f34e3cab48a5579f3e7595031e72e"
        previous_harness = "9c2670d3bce5275e0d1610272958121af87787bb"
        with patch.dict(os.environ, {
            "DSH_COMPAT_PAIR": "released-023",
            "DSH_COMPAT_LOG": str(self.home / "pair-logs"),
            "DSH_COMPAT_BIN": str(self.harness / "apps/cli/lib/bin.js"),
            "DSH_COMPAT_HOME": str(self.home), "DSH_COMPAT_CWD": str(self.cwd),
            "DSH_COMPAT_HARNESS_ROOT": str(self.harness), "DSH_COMPAT_TUI_ROOT": str(self.tui),
        }):
            spec = importlib.util.spec_from_file_location("released_023_driver", ROOT / "scripts/live-upstream-tui.py")
            released = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(released)
        self.assertEqual(released.EXPECTED_HARNESS_HEAD, "bb6cdc38265d7e445b9ae6e18ff025cc918a9b87")
        self.assertEqual(released.EXPECTED_TUI_HEAD, published)
        heads = {str(self.harness): released.EXPECTED_HARNESS_HEAD, str(self.tui): published}
        with patch.object(released, "git_head", side_effect=lambda root: heads[root]):
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())
            (self.harness / "apps/cli/package.json").write_text('{"name":"@deepseek-ai/dsh","version":"0.3.0-rc.1"}')
            (self.tui / "package.json").write_text('{"name":"@deepseek-harness-tui/dsh-tui","version":"0.21.2"}')
            report = released.Report()
            released.validate_sources(report)
            self.assertTrue(all(row["ok"] for row in report.rows))
            heads[str(self.tui)] = previous_tui
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())
            heads[str(self.tui)] = published
            heads[str(self.harness)] = previous_harness
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())

    def test_released_024_pair_checks_published_sources(self):
        published = "6c1aaa8a280df5fa3b11d00245ea40f2767076a5"
        previous_tui = "3c94e1d92ef5f10190d27b93fb4bd2dc6665e811"
        previous_harness = "bb6cdc38265d7e445b9ae6e18ff025cc918a9b87"
        with patch.dict(os.environ, {
            "DSH_COMPAT_PAIR": "released-024",
            "DSH_COMPAT_LOG": str(self.home / "pair-logs"),
            "DSH_COMPAT_BIN": str(self.harness / "apps/cli/lib/bin.js"),
            "DSH_COMPAT_HOME": str(self.home), "DSH_COMPAT_CWD": str(self.cwd),
            "DSH_COMPAT_HARNESS_ROOT": str(self.harness), "DSH_COMPAT_TUI_ROOT": str(self.tui),
        }):
            spec = importlib.util.spec_from_file_location("released_024_driver", ROOT / "scripts/live-upstream-tui.py")
            released = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(released)
        self.assertEqual(released.EXPECTED_HARNESS_HEAD, "3c8592f5417a5cb74e52832ac656260f3a3b58ee")
        self.assertEqual(released.EXPECTED_TUI_HEAD, published)
        heads = {str(self.harness): released.EXPECTED_HARNESS_HEAD, str(self.tui): published}
        with patch.object(released, "git_head", side_effect=lambda root: heads[root]):
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())
            (self.harness / "apps/cli/package.json").write_text('{"name":"@deepseek-ai/dsh","version":"0.3.0-rc.2"}')
            (self.tui / "package.json").write_text('{"name":"@deepseek-harness-tui/dsh-tui","version":"0.21.3"}')
            report = released.Report()
            released.validate_sources(report)
            self.assertTrue(all(row["ok"] for row in report.rows))
            heads[str(self.tui)] = previous_tui
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())
            heads[str(self.tui)] = published
            heads[str(self.harness)] = previous_harness
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())

    def test_profile_ids_reads_v3_environment_directories(self):
        other = self.home / "other"
        other.mkdir()
        self.workspace.write_text(json.dumps({
            "tables": {
                "workspaces": {
                    "current": {"defaultEnvironmentId": "env-current", "sessionIds": ["keep", "doomed"]},
                    "other": {"defaultEnvironmentId": "env-other", "sessionIds": ["elsewhere"]},
                    "legacy": {"path": str(self.cwd), "sessionIds": ["legacy"]},
                },
                "environments": {
                    "env-current": {"resources": [{"kind": "dir", "path": str(self.cwd)}]},
                    "env-other": {"resources": [{"kind": "dir", "path": str(other)}]},
                },
            }
        }))
        self.assertEqual(driver.profile_ids(), ["keep", "doomed", "legacy"])

    def test_released_027_pair_checks_published_sources(self):
        published = "8f7445c0172632c2f727988e6b74df259e6bc64c"
        previous_tui = "e16ced9341547e0b86fc311a2f73187ca36cafe6"
        previous_harness = "a27af8b2726eccfcbdbffc1c79b5100248bb81bc"
        with patch.dict(os.environ, {
            "DSH_COMPAT_PAIR": "released-027",
            "DSH_COMPAT_LOG": str(self.home / "pair-logs"),
            "DSH_COMPAT_BIN": str(self.harness / "apps/cli/lib/bin.js"),
            "DSH_COMPAT_HOME": str(self.home), "DSH_COMPAT_CWD": str(self.cwd),
            "DSH_COMPAT_HARNESS_ROOT": str(self.harness), "DSH_COMPAT_TUI_ROOT": str(self.tui),
        }):
            spec = importlib.util.spec_from_file_location("released_027_driver", ROOT / "scripts/live-upstream-tui.py")
            released = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(released)
        self.assertEqual(released.EXPECTED_HARNESS_HEAD, "29eacede0b60be1d4943f53ab40854d55a207ffd")
        self.assertEqual(released.EXPECTED_TUI_HEAD, published)
        heads = {str(self.harness): released.EXPECTED_HARNESS_HEAD, str(self.tui): published}
        with patch.object(released, "git_head", side_effect=lambda root: heads[root]):
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())
            (self.harness / "apps/cli/package.json").write_text('{"name":"@deepseek-ai/dsh","version":"0.4.0-rc.2"}')
            (self.tui / "package.json").write_text('{"name":"@deepseek-harness-tui/dsh-tui","version":"0.22.2"}')
            report = released.Report()
            released.validate_sources(report)
            self.assertTrue(all(row["ok"] for row in report.rows))
            heads[str(self.tui)] = previous_tui
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())
            heads[str(self.tui)] = published
            heads[str(self.harness)] = previous_harness
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())

    def test_released_026_pair_checks_published_sources(self):
        published = "e16ced9341547e0b86fc311a2f73187ca36cafe6"
        previous_tui = "e6502f69d8f4fcccd2775c00c8f7ad07b76313e8"
        previous_harness = "42235f1263a2e7bd2e07617d27f498dcbb77a261"
        with patch.dict(os.environ, {
            "DSH_COMPAT_PAIR": "released-026",
            "DSH_COMPAT_LOG": str(self.home / "pair-logs"),
            "DSH_COMPAT_BIN": str(self.harness / "apps/cli/lib/bin.js"),
            "DSH_COMPAT_HOME": str(self.home), "DSH_COMPAT_CWD": str(self.cwd),
            "DSH_COMPAT_HARNESS_ROOT": str(self.harness), "DSH_COMPAT_TUI_ROOT": str(self.tui),
        }):
            spec = importlib.util.spec_from_file_location("released_026_driver", ROOT / "scripts/live-upstream-tui.py")
            released = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(released)
        self.assertEqual(released.EXPECTED_HARNESS_HEAD, "a27af8b2726eccfcbdbffc1c79b5100248bb81bc")
        self.assertEqual(released.EXPECTED_TUI_HEAD, published)
        heads = {str(self.harness): released.EXPECTED_HARNESS_HEAD, str(self.tui): published}
        with patch.object(released, "git_head", side_effect=lambda root: heads[root]):
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())
            (self.harness / "apps/cli/package.json").write_text('{"name":"@deepseek-ai/dsh","version":"0.4.0-rc.1"}')
            (self.tui / "package.json").write_text('{"name":"@deepseek-harness-tui/dsh-tui","version":"0.22.1"}')
            report = released.Report()
            released.validate_sources(report)
            self.assertTrue(all(row["ok"] for row in report.rows))
            heads[str(self.tui)] = previous_tui
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())
            heads[str(self.tui)] = published
            heads[str(self.harness)] = previous_harness
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())

    def test_released_025_pair_checks_published_sources(self):
        published = "e6502f69d8f4fcccd2775c00c8f7ad07b76313e8"
        previous_tui = "6c1aaa8a280df5fa3b11d00245ea40f2767076a5"
        previous_harness = "3c8592f5417a5cb74e52832ac656260f3a3b58ee"
        with patch.dict(os.environ, {
            "DSH_COMPAT_PAIR": "released-025",
            "DSH_COMPAT_LOG": str(self.home / "pair-logs"),
            "DSH_COMPAT_BIN": str(self.harness / "apps/cli/lib/bin.js"),
            "DSH_COMPAT_HOME": str(self.home), "DSH_COMPAT_CWD": str(self.cwd),
            "DSH_COMPAT_HARNESS_ROOT": str(self.harness), "DSH_COMPAT_TUI_ROOT": str(self.tui),
        }):
            spec = importlib.util.spec_from_file_location("released_025_driver", ROOT / "scripts/live-upstream-tui.py")
            released = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(released)
        self.assertEqual(released.EXPECTED_HARNESS_HEAD, "42235f1263a2e7bd2e07617d27f498dcbb77a261")
        self.assertEqual(released.EXPECTED_TUI_HEAD, published)
        heads = {str(self.harness): released.EXPECTED_HARNESS_HEAD, str(self.tui): published}
        with patch.object(released, "git_head", side_effect=lambda root: heads[root]):
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())
            (self.harness / "apps/cli/package.json").write_text('{"name":"@deepseek-ai/dsh","version":"0.3.0-rc.5"}')
            (self.tui / "package.json").write_text('{"name":"@deepseek-harness-tui/dsh-tui","version":"0.21.4"}')
            report = released.Report()
            released.validate_sources(report)
            self.assertTrue(all(row["ok"] for row in report.rows))
            heads[str(self.tui)] = previous_tui
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())
            heads[str(self.tui)] = published
            heads[str(self.harness)] = previous_harness
            with self.assertRaises(SystemExit):
                released.validate_sources(released.Report())

    def test_sandbox_aliases_are_canonicalized_before_spawning(self):
        alias = self.home / "alias"
        alias.symlink_to(self.home, target_is_directory=True)
        with patch.dict(os.environ, {
            "DSH_COMPAT_PAIR": "validated", "DSH_COMPAT_BIN": "/unused/bin.js",
            "DSH_COMPAT_HOME": str(alias), "DSH_COMPAT_CWD": str(alias / "profile"),
        }):
            spec = importlib.util.spec_from_file_location("alias_driver", ROOT / "scripts/live-upstream-tui.py")
            aliased = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(aliased)
        self.assertEqual(aliased.HOME, str(self.home))
        self.assertEqual(aliased.CWD, str(self.cwd))

    def test_unknown_pair_is_refused_before_profile_changes(self):
        with patch.dict(os.environ, {"DSH_COMPAT_PAIR": "unreviewed-latest"}):
            spec = importlib.util.spec_from_file_location("unknown_driver", ROOT / "scripts/live-upstream-tui.py")
            unknown = importlib.util.module_from_spec(spec)
            with self.assertRaisesRegex(SystemExit, "unknown DSH_COMPAT_PAIR"):
                spec.loader.exec_module(unknown)
        self.assertEqual(self.workspace.read_text(), "profile must not change")

    def prepare_profile(self):
        sources = {key: json.loads((root / "package.json").read_text())
                   for key, root in (("plugin", self.plugin), ("tui", self.tui))}
        deps = {source["name"]: f"file:{self.home / (key + '.tgz')}" for key, source in sources.items()}
        (self.cwd / "package.json").write_text(json.dumps({"dependencies": deps}))
        installed = {}
        for key, source in sources.items():
            path = self.cwd / "node_modules" / source["name"] / "package.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(source))
            installed[key] = path
        return installed

    def test_installed_versions_follow_source_manifests_including_prereleases(self):
        for root, name, version in ((self.plugin, "@example/renamed-plugin", "1.2.0-beta.3"),
                                    (self.tui, "@example/renamed-tui", "0.19.0-rc.1")):
            (root / "package.json").write_text(json.dumps({"name": name, "version": version}))
        self.prepare_profile()
        driver.validate_profile(self.report)
        self.assertEqual([row["name"] for row in self.report.rows], ["profile-file-deps", "installed-versions"])
        self.assertTrue(all(row["ok"] for row in self.report.rows))

    def test_wrong_installed_version_fails_before_host_or_profile_changes(self):
        for key in ("plugin", "tui"):
            with self.subTest(key=key):
                installed = self.prepare_profile()
                manifest = json.loads(installed[key].read_text())
                manifest["version"] = "wrong"
                installed[key].write_text(json.dumps(manifest))
                with patch.object(driver.subprocess, "check_output", return_value="v22.23.4"):
                    self.assert_preflight_refuses("installed-versions")

    def test_wrong_installed_package_identity_is_refused(self):
        installed = self.prepare_profile()
        manifest = json.loads(installed["plugin"].read_text())
        manifest["name"] = "different-package"
        installed["plugin"].write_text(json.dumps(manifest))
        with self.assertRaises(SystemExit):
            driver.validate_profile(self.report)
        self.assertEqual(self.report.rows[-1]["name"], "installed-versions")
        self.assertFalse(self.report.rows[-1]["ok"])

    def test_registry_dependency_is_refused_before_host_or_profile_changes(self):
        self.prepare_profile()
        profile = self.cwd / "package.json"
        manifest = json.loads(profile.read_text())
        manifest["dependencies"]["dsh-session-cleanup"] = "latest"
        profile.write_text(json.dumps(manifest))
        with patch.object(driver.subprocess, "check_output", return_value="v22.23.4"):
            self.assert_preflight_refuses("profile-file-deps")

    def test_missing_projection_refuses_confirmation(self):
        host = Mock()
        with self.assertRaises(SystemExit):
            driver.confirm_switch(host, self.report, "doomed", [])
        host.key.assert_not_called()
        self.assertEqual(self.report.rows[-1]["name"], "switch-proj-before")

    def test_existing_projection_allows_confirmation(self):
        (self.proj / "doomed.json").write_text("{}")
        host = Mock()
        driver.confirm_switch(host, self.report, "doomed", [])
        host.key.assert_called_once_with(b"\r")
        self.assertTrue(self.report.rows[-1]["ok"])

    def run_delete(self, *, publish_first=True, fail=False, retry=False, other_workspace=False, operation="rmSync", workspace_v3=False):
        node = os.environ.get("DSH_COMPAT_NODE") or shutil.which("node")
        self.assertTrue(node, "Node is required to exercise the real deletion observer")
        target = self.home / "sessions/project/doomed"
        target.mkdir(parents=True)
        (target / "log.jsonl").write_text("{}\n")
        unrelated = self.home / "unrelated"
        unrelated.mkdir()
        trace = self.home / "trace.jsonl"
        env = {**os.environ, "DSH_COMPAT_CWD": str(self.cwd),
               "DSH_COMPAT_DELETE_TARGETS": json.dumps([str(target)]),
               "DSH_COMPAT_DELETE_TRACE": str(trace),
               "DSH_COMPAT_DELETE_WORKSPACE": str(self.workspace)}
        if workspace_v3:
            data = {"tables": {
                "workspaces": {"current": {"defaultEnvironmentId": "env-current", "sessionIds": ["doomed"]}},
                "environments": {"env-current": {"resources": [{"kind": "dir", "path": str(self.cwd)}]}},
            }}
        else:
            data = {"tables": {"workspaces": {"current": {"path": str(self.cwd), "sessionIds": ["doomed"]}}}}
        self.workspace.write_text(json.dumps(data))
        data["tables"]["workspaces"]["current"]["sessionIds"].append("adopted")
        if other_workspace:
            data["tables"]["workspaces"]["current"]["sessionIds"] = ["doomed"]
            if workspace_v3:
                data["tables"]["workspaces"]["other"] = {"defaultEnvironmentId": "env-other", "sessionIds": ["adopted"]}
                data["tables"]["environments"]["env-other"] = {"resources": [{"kind": "dir", "path": str(self.home)}]}
            else:
                data["tables"]["workspaces"]["other"] = {"path": str(self.home), "sessionIds": ["adopted"]}
        publish = f"writeFileSync({json.dumps(str(self.workspace))}, {json.dumps(json.dumps(data))});"
        delete = f"rmSync({json.dumps(str(target))}, {{recursive: {str(not fail).lower()}}});"
        if retry:
            delete = f"try {{ rmSync({json.dumps(str(target))}); }} catch {{}}" + delete
        if operation == "renameSync":
            delete = f"renameSync({json.dumps(str(target))}, {json.dumps(str(target) + '-trashed')});"
        elif operation == "trash-process":
            # A local executable fixture exercises the real spawn/close boundary,
            # without invoking Finder or depending on a desktop trash provider.
            provider = self.home / "trash"
            provider.write_text(f"#!{node}\nrequire('node:fs').renameSync(process.argv[2], process.argv[2] + '-trashed');\n")
            provider.chmod(0o755)
            env["PATH"] = str(self.home) + os.pathsep + env.get("PATH", "")
            delete = f"await new Promise((resolve, reject) => {{ const p = spawn('trash', [{json.dumps(str(target))}]); p.on('error', reject); p.on('close', code => code === 0 ? resolve() : reject(new Error(String(code)))); }});"
        elif operation == "missing-providers":
            # Exercise the real runner: ENOENT resolves on error, before close.
            # Keep every provider off PATH, then use the real filesystem fallback.
            empty_bin = self.home / "empty-bin"
            empty_bin.mkdir()
            env["PATH"] = str(empty_bin)
            trash = self.home / "Trash"
            trash.mkdir()
            env["DSH_SESSION_TRASH_DIR"] = str(trash)
            delete = (f"const {{ trashPath }} = await import({json.dumps((ROOT / 'lib/src/trash.js').as_uri())});"
                      f"const result = await trashPath({json.dumps(str(target))});"
                      "if (!result.ok) throw new Error(result.error);")
        script = 'import { rmSync, renameSync, writeFileSync } from "node:fs";\nimport { spawn } from "node:child_process";\n'
        script += f"rmSync({json.dumps(str(unrelated))}, {{recursive: true}});\n"
        script += publish + delete if publish_first else delete + publish
        result = subprocess.run([node, "--require", str(driver.DELETE_OBSERVER), "--input-type=module", "-e", script],
                                env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, not fail, result.stderr)
        events = [json.loads(line) for line in trace.read_text().splitlines()]
        return target, events

    def test_immediate_switch_and_delete_pass_when_observed_after_completion(self):
        target, events = self.run_delete()
        self.assertFalse(target.exists())
        self.assertEqual(len(events), 2)  # Unrelated deletions were not recorded.
        self.assertTrue(driver.deletion_order_ok(events, [target], "adopted"))

    def test_v3_workspace_environment_records_switch_order(self):
        target, events = self.run_delete(workspace_v3=True)
        self.assertFalse(target.exists())
        self.assertEqual(len(events), 2)
        self.assertTrue(driver.deletion_order_ok(events, [target], "adopted"))

    def test_real_trash_rename_is_observed(self):
        target, events = self.run_delete(operation="renameSync")
        self.assertFalse(target.exists())
        self.assertTrue(Path(str(target) + "-trashed").is_dir())
        self.assertEqual([e["operation"] for e in events], ["renameSync", "renameSync"])
        self.assertTrue(driver.deletion_order_ok(events, [target], "adopted"))

    def test_trash_process_close_is_recorded_before_cleanup_continues(self):
        target, events = self.run_delete(operation="trash-process")
        self.assertFalse(target.exists())
        self.assertTrue(Path(str(target) + "-trashed").is_dir())
        self.assertEqual([e["operation"] for e in events], ["trash", "trash"])
        self.assertTrue(driver.deletion_order_ok(events, [target], "adopted"))

    def test_missing_trash_providers_complete_once_before_successful_fallback(self):
        target, events = self.run_delete(operation="missing-providers")
        operations = ["trash", "trash-put", "gio", "kioclient5", "kioclient", "osascript", "renameSync"]
        self.assertFalse(target.exists())
        self.assertEqual((self.home / "Trash" / target.name / "log.jsonl").read_text(), "{}\n")
        # The later close events must not duplicate error completions or overlap
        # the next provider's before-delete event.
        self.assertEqual(len(events), 2 * len(operations))
        for i, operation in enumerate(operations):
            before, after = events[2 * i:2 * i + 2]
            self.assertEqual([before["event"], after["event"]], ["before-delete", "after-delete"])
            self.assertEqual([before["operation"], after["operation"]], [operation, operation])
            self.assertTrue(before["exists"])
            self.assertEqual(after["exists"], operation != "renameSync")
        self.assertTrue(driver.deletion_order_ok(events, [target], "adopted"))

    def test_fresh_workspace_requires_boot_and_clean_exit(self):
        self.workspace.unlink()
        host = Mock()
        host.wait_ready.return_value = True
        def exit_host(_timeout):
            self.workspace.write_text("{}")
            return 0
        host.wait_exit.side_effect = exit_host
        with patch.object(driver, "Tui", return_value=host):
            driver.initialize_workspace(self.report)
        host.type_line.assert_called_once_with("/exit")
        host.close.assert_called_once()
        self.assertTrue(self.report.rows[-1]["ok"])

    def test_existing_workspace_does_not_boot_an_extra_host(self):
        with patch.object(driver, "Tui") as host:
            driver.initialize_workspace(self.report)
        host.assert_not_called()

    def test_workspace_initialization_fails_if_boot_fails(self):
        self.workspace.unlink()
        host = Mock()
        host.wait_ready.return_value = False
        with patch.object(driver, "Tui", return_value=host), self.assertRaises(SystemExit):
            driver.initialize_workspace(self.report)
        host.close.assert_called_once()
        host.type_line.assert_not_called()

    def test_ready_dismisses_fresh_onboarding_without_credentials(self):
        host = object.__new__(driver.Tui)
        host.exit_code = None
        host.seen = Mock(side_effect=[False, True, False, True])
        host.key = Mock()
        self.assertTrue(host.wait_ready())
        host.key.assert_called_once_with(b"\x1b")

    def test_macos_process_proof_uses_ps_and_lsof(self):
        with patch.object(driver.sys, "platform", "darwin"), patch.object(driver.subprocess, "check_output", side_effect=[
            "node /source/apps/cli/lib/bin.js\n", "p123\nn/source/native/system/system.node\nn/unrelated\n",
        ]) as run:
            proof = driver.proc_proof(123)
        self.assertEqual(proof["cmdline"], "node /source/apps/cli/lib/bin.js")
        self.assertEqual(proof["maps"], ["/source/native/system/system.node"])
        self.assertEqual(run.call_count, 2)

    def test_deletion_before_publication_fails(self):
        target, events = self.run_delete(publish_first=False)
        self.assertFalse(driver.deletion_order_ok(events, [target], "adopted"))

    def test_new_id_in_another_workspace_does_not_prove_switch(self):
        target, events = self.run_delete(other_workspace=True)
        self.assertFalse(driver.deletion_order_ok(events, [target], "adopted"))

    def test_failed_delete_cannot_pass_order_check(self):
        target, events = self.run_delete(fail=True)
        self.assertTrue(target.exists())
        self.assertEqual(len(events), 2)
        self.assertFalse(driver.deletion_order_ok(events, [target], "adopted"))

    def test_successful_retry_preserves_order_evidence(self):
        target, events = self.run_delete(retry=True)
        self.assertFalse(target.exists())
        self.assertEqual(len(events), 4)
        self.assertTrue(events[1]["exists"])
        self.assertFalse(events[3]["exists"])
        self.assertTrue(driver.deletion_order_ok(events, [target], "adopted"))

    def test_missing_wrong_reversed_or_truncated_events_fail_closed(self):
        target, events = self.run_delete()
        for broken in ([], events[:1], list(reversed(events)), events + events[:1]):
            with self.subTest(events=broken):
                self.assertFalse(driver.deletion_order_ok(broken, [target], "adopted"))
        self.assertFalse(driver.deletion_order_ok(events, [], "adopted"))
        self.assertFalse(driver.deletion_order_ok(events, [target], "other-id"))
        self.assertFalse(driver.deletion_order_ok(events, [target, target.parent / "missing"], "adopted"))


class ChildFailureTests(unittest.TestCase):
    def test_child_pins_english_ui_even_without_a_locale(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            evidence = home / "child-env.json"
            executable = home / "inspect-env.py"
            executable.write_text(
                "import json, os\nfrom pathlib import Path\n"
                f"Path({str(evidence)!r}).write_text(json.dumps({{'language': os.environ['DSH_TUI_LANG'], 'home': os.environ['HOME']}}))\n")
            script = f'''
import importlib.util, os, sys
os.environ.update({{"DSH_COMPAT_PAIR": "validated", "DSH_COMPAT_BIN": {str(executable)!r},
                    "DSH_COMPAT_HOME": {temp!r}, "DSH_COMPAT_CWD": {temp!r}, "DSH_TUI_LANG": "zh"}})
for key in ("LANG", "LC_ALL", "LC_MESSAGES"):
    os.environ.pop(key, None)
spec = importlib.util.spec_from_file_location("driver", {str(ROOT / "scripts/live-upstream-tui.py")!r})
driver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(driver)
driver.CLI = sys.executable
tui = driver.Tui([])
try:
    assert tui.wait_exit(5) == 0
finally:
    tui.close()
'''
            result = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(evidence.read_text()), {"language": "en", "home": str(home.resolve())})

    def test_child_setup_and_exec_failures_exit_127_without_running_atexit(self):
        with tempfile.TemporaryDirectory() as temp:
            for mode in ("setup", "exec"):
                with self.subTest(mode=mode):
                    marker = Path(temp) / f"{mode}-atexit"
                    script = f'''
import atexit, importlib.util, json, os
os.environ.update({{"DSH_COMPAT_PAIR": "validated", "DSH_COMPAT_BIN": "/unused/bin.js",
                    "DSH_COMPAT_HOME": {temp!r}, "DSH_COMPAT_CWD": {temp!r}}})
spec = importlib.util.spec_from_file_location("driver", {str(ROOT / "scripts/live-upstream-tui.py")!r})
driver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(driver)
def on_exit():
    with open({str(marker)!r}, "a") as out:
        out.write(str(os.getpid()) + "\\n")
atexit.register(on_exit)
driver.CLI = "/nonexistent-dsh-review-node"
if {mode!r} == "setup":
    driver.CWD = "/nonexistent-dsh-review-cwd"
tui = driver.Tui([])
try:
    code = tui.wait_exit(5)
    print(json.dumps({{"code": code, "parent": os.getpid(), "child": tui.pid}}))
finally:
    tui.close()
'''
                    result = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, timeout=10)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    data = json.loads(result.stdout)
                    self.assertEqual(data["code"], 127)
                    self.assertEqual(marker.read_text().splitlines(), [str(data["parent"])])


if __name__ == "__main__":
    unittest.main()
