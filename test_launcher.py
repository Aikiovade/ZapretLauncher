"""Windows smoke tests. Never start the driver, proxy, or network tests."""

from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import flowseal
import os

_TEMP = tempfile.TemporaryDirectory()
os.environ["ZAPRET_DATA_DIR"] = _TEMP.name
import zapret_new_win as launcher
from webapp import Api


class BundleTests(unittest.TestCase):
    def test_profiles(self):
        with tempfile.TemporaryDirectory() as temp:
            with ZipFile(launcher.DATA_ARCHIVE_NAME) as bundle:
                self.assertIsNone(bundle.testzip())
                bundle.extractall(temp)
            root = Path(temp) / flowseal.FOLDER_NAME
            for name in (launcher.TGWS_PROXY_EXE, "bin/winws2.exe"):
                self.assertTrue((root / name).is_file())
            settings = flowseal.settings(root)
            profiles = flowseal.profiles(root)
            self.assertEqual(len(profiles), 24)
            for name in profiles:
                with self.subTest(name=name):
                    cmd = flowseal.command_line(root, name, settings)
                    self.assertIn("winws2.exe", cmd)
                    self.assertIn("zapret-lib.lua", cmd)
                    self.assertNotIn("%", cmd)
                    self.assertNotIn("^", cmd)
                    self.assertLess(len(cmd), 32767)
            with self.assertRaises(ValueError):
                flowseal.command_line(root, "../other.bat", settings)


class LauncherTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        with ZipFile(launcher.DATA_ARCHIVE_NAME) as bundle:
            bundle.extractall(temp.name)
        cls.enterClassContext(patch.object(
            launcher, "locate_zapret_dir",
            return_value=str(Path(temp.name) / flowseal.FOLDER_NAME),
        ))

    def setUp(self):
        self.enterContext(patch.object(launcher, "is_dev_mode", return_value=True))
        self.api = Api()
        self.api.sound_enabled = False
        self.addCleanup(self.api._shutdown)

    def _finish_scan(self, mode):
        a = self.api
        old = a.selected_bat
        winner = next(f for f in a.get_state()["strategies"] if f != old)

        def scan(backend, root, names, cancel, publish):
            publish(1, old, {}, None)
            if mode == "cancel":
                cancel.set()
            publish(2, winner, {} if mode == "empty" else {"Telegram": 12},
                    None if mode == "empty" else winner)

        with patch.object(launcher, "external_engine", return_value=False), \
                patch("profile_checks.measure", return_value={}), \
                patch("profile_checks.scan", scan):
            a.autotest["running"] = True
            a._submit("scan", [old, winner], wait=True, timeout=3)
        self.assertFalse(a.autotest["running"])
        self.assertEqual(a.selected_bat, winner if mode == "ok" else old)
        self.assertEqual(a.status, "ON" if mode == "ok" else "OFF")

    def test_auto_start_winner(self):
        self._finish_scan("ok")

    def test_empty_scan_stays_off(self):
        self._finish_scan("empty")

    def test_cancel_stays_off(self):
        self._finish_scan("cancel")

    def test_failed_winner_restores_selection(self):
        with patch.object(self.api.backend, "start", return_value=False):
            self._finish_scan("failed")

    def test_launcher_icon_and_tray_status(self):
        with launcher.Image.open(launcher.resource_path("icon.ico")) as icon:
            for size in (16, 20, 24, 32, 40, 48, 64, 96, 128, 256):
                self.assertIn((size, size), icon.ico.sizes())
        colors = set()
        for state in ("ON", "BUSY", "OFF"):
            with patch.object(self.api, "status", state):
                tray = self.api._tray_icon_image()
                self.assertEqual(tray.size, (32, 32))
                self.assertEqual(tray.getpixel((0, 0))[3], 0)
                colors.add(tray.getpixel((25, 25)))
        self.assertEqual(len(colors), 3)

    def test_cycle(self):
        for i in range(50):
            self.assertTrue(self.api.toggle()["ok"])
            self.assertEqual(self.api.status, "ON" if i % 2 == 0 else "OFF")

    def test_switch_rollback(self):
        a = self.api
        a.toggle()
        prev = a.selected_bat
        name = next(f for f in a.get_state()["strategies"] if f != prev)
        with patch.object(a.backend, "start", side_effect=[False, True]):
            self.assertFalse(a.select_strategy(name)["ok"])
            self.assertEqual(a.selected_bat, prev)
            self.assertEqual(a.status, "ON")

    def test_foreign_instance(self):
        backend = launcher.WinwsBackend()
        with (
            patch.object(launcher, "external_engine", return_value=True),
            patch.object(flowseal, "launch") as launch,
        ):
            self.assertFalse(backend.start(".", "general.bat"))
            backend.stop()
            launch.assert_not_called()

    def test_close(self):
        self.api.toggle()
        self.api._shutdown()
        self.assertFalse(self.api.backend.health_ok())
        self.assertFalse(self.api.toggle()["ok"])

    def test_busy(self):
        self.api.test_state["running"] = True
        self.assertFalse(self.api.toggle()["ok"])
        self.assertFalse(self.api.select_strategy("general.bat")["ok"])

    def test_settings(self):
        self.assertFalse(self.api.set_setting("minimal", True)["ok"])
        self.assertTrue(self.api.set_setting("sound", False)["ok"])
        self.assertFalse(self.api.get_state()["settings"]["sound"])

    def test_concurrent_toggles(self):
        import threading

        entered = threading.Event()
        release = threading.Event()

        def slow(*args):
            entered.set()
            return release.wait(5)

        with patch.object(self.api.backend, "start", side_effect=slow) as start:
            thread = threading.Thread(target=self.api.toggle)
            thread.start()
            self.assertTrue(entered.wait(2))
            try:
                for _ in range(40):
                    self.assertFalse(self.api.toggle()["ok"])
            finally:
                release.set()
                thread.join(5)
            self.assertEqual(self.api.status, "ON")
            start.assert_called_once()

    def test_sound_assets(self):
        import wave
        import array

        for name in ("start", "stop"):
            with wave.open("sounds/" + name + ".wav", "rb") as wav:
                self.assertEqual(wav.getframerate(), 44100)
                self.assertEqual(wav.getnchannels(), 1)
                samples = array.array("h", wav.readframes(wav.getnframes()))
                self.assertLess(max(map(abs, samples)), 10000)
                self.assertGreater(max(map(abs, samples)), 1000)
                self.assertLess(abs(samples[-1]), 5)

    def test_bridge_has_no_native_objects(self):
        from webapp import bridge

        actions = vars(bridge(self.api))
        self.assertIn("toggle", actions)
        self.assertNotIn("window", actions)
        self.assertTrue(all(callable(value) for value in actions.values()))

    def test_config_persistent(self):
        import json

        self.api.set_setting("sound", False)
        data = json.loads(Path(launcher.CONFIG_PATH).read_text(encoding="utf-8"))
        self.assertNotIn("minimal", data)
        self.assertFalse(data["sound"])

    def test_scan_all_without_changing_profile(self):
        import profile_checks as checks
        import threading

        names = ["one", "two", "three"]
        rows = iter([{"a": 10, "b": 10}, {"a": 1}, {"a": 5, "b": 6}])
        before = self.api.selected_bat
        log = []
        best = checks.scan(
            self.api.backend,
            ".",
            names,
            threading.Event(),
            lambda *args: log.append(args),
            check=lambda: next(rows),
            settle=0,
        )
        self.assertEqual(best, "three")
        self.assertEqual(len(log), 6)
        self.assertFalse(self.api.backend.health_ok())
        self.assertEqual(self.api.selected_bat, before)

    def test_cancel_profile_scan(self):
        import profile_checks as checks
        import threading

        cancel = threading.Event()

        def stop():
            cancel.set()
            return {"a": 1}

        best = checks.scan(
            self.api.backend,
            ".",
            ["one", "two"],
            cancel,
            lambda *args: None,
            check=stop,
            settle=0,
        )
        self.assertIsNone(best)
        self.assertFalse(self.api.backend.health_ok())

    def test_demo_cannot_publish_fake_scores(self):
        self.assertEqual(self.api.auto_test_strategies()["error"], "demo")
