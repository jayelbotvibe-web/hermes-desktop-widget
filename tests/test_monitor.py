"""Behavioral checks for removable drives, sampler counters, and Qt rendering."""

import copy
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["QT_SCALE_FACTOR"] = "1"

from PyQt5.QtCore import QCoreApplication, QEvent, QPoint, QRect
from PyQt5.QtWidgets import QApplication

SCRIPT = Path(os.environ.get("HERMES_MONITOR_UNDER_TEST", Path(__file__).resolve().parents[1] / "hermes-monitor"))
NS = {"__name__": "hermes_monitor_test"}
exec(compile(SCRIPT.read_text(), str(SCRIPT), "exec"), NS)
APP = QApplication.instance() or QApplication([])
GIB = 1024 ** 3


def snapshot():
    return dict(
        cpu=12, temperature=56,
        ram=dict(percent=22, used=6.7*GIB, total=30.5*GIB),
        gpu=dict(util=7, used=384, total=4096, temperature=50),
        disks=[
            dict(path=path, mounted=i < 2, used=335*GIB if i == 0 else 68.8*GIB if i == 1 else None,
                 total=467.3*GIB if i == 0 else 238.5*GIB if i == 1 else None,
                 percent=76 if i == 0 else 29 if i == 1 else None)
            for i, (path, label) in enumerate(NS["DISKS"])
        ],
        processes=[dict(name="a-very-long-process-name-that-needs-eliding", pid=1007282, cpu=1200, mem=12.5)],
        iface="wlo1", ip="192.168.88.101", up=46000, down=1200000,
        labs=[("Pentest", "off", NS["QUIET"]), ("Forensics", "root fs", NS["AMBER"]),
              ("SIFT VM", "stopped", NS["QUIET"]), ("VPN", "down", NS["QUIET"])],
    )


class DiskTests(unittest.TestCase):
    def test_unmounted_drive_never_reads_parent_filesystem(self):
        with patch.object(NS["os"].path, "ismount", return_value=False), \
             patch.object(NS["psutil"], "disk_usage") as usage:
            result = NS["disk_stats"](NS["DISKS"][1][0])
        self.assertFalse(result["mounted"])
        self.assertIsNone(result["used"])
        usage.assert_not_called()

    def test_drive_disappearing_between_checks_is_tolerated(self):
        with patch.object(NS["os"].path, "ismount", return_value=True), \
             patch.object(NS["psutil"], "disk_usage", side_effect=OSError("device removed")):
            result = NS["disk_stats"](NS["DISKS"][1][0])
        self.assertIsNone(result["percent"])


class SamplerTests(unittest.TestCase):
    def test_counter_reset_and_interface_change_do_not_spike(self):
        counter = SimpleNamespace(bytes_sent=2000, bytes_recv=4000)
        fake_psutil = SimpleNamespace(
            virtual_memory=lambda: SimpleNamespace(percent=22, used=6*GIB, total=30*GIB),
            net_io_counters=lambda **kwargs: {"wlo1": counter, "eth0": counter},
            cpu_percent=lambda **kwargs: 12,
        )
        with patch.dict(NS, psutil=fake_psutil, cpu_temp=lambda: 50,
                        disk_stats=lambda path: dict(path=path, mounted=False),
                        primary_interface=lambda: ("wlo1", "192.168.1.2"),
                        command_output=lambda args: None, gpu_stats=lambda: None,
                        top_processes=lambda: []), \
             patch.object(NS["time"], "monotonic", return_value=102):
            sampler = NS["Sampler"]()
            sampler.previous_net = ("wlo1", 100, 1000, 2000)
            data = sampler.sample()
            self.assertEqual((data["up"], data["down"]), (500, 1000))
            sampler.previous_net = ("wlo1", 100, 5000, 6000)
            data = sampler.sample()
            self.assertEqual((data["up"], data["down"]), (0, 0))
            NS["primary_interface"] = lambda: ("eth0", "10.0.0.1")
            sampler.previous_net = ("wlo1", 100, 1000, 2000)
            data = sampler.sample()
            self.assertEqual((data["up"], data["down"]), (0, 0))


class WidgetTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = Path(self.tmp.name) / "config.json"
        self.config.write_text('{"x":1546,"y":34}')
        self.settings = patch.dict(NS, CONFIG_DIR=Path(self.tmp.name), CONFIG_FILE=self.config)
        self.settings.start()
        self.widget = NS["HermesMonitor"](start_sampler=False)

    def tearDown(self):
        self.widget.close()
        self.widget.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
        self.settings.stop()
        self.tmp.cleanup()

    def test_render_lifetimes_and_hardware_unavailable(self):
        data = snapshot()
        with self.assertNoLogs(NS["LOG"], level="ERROR"):
            for i in range(75):
                data["cpu"] = 100 if i % 2 else 0
                data["gpu"] = None if i % 2 else dict(util=100, used=24000, total=24576, temperature=86)
                data["up"] = 1000**3 if i % 2 else 0
                self.widget.apply_snapshot(copy.deepcopy(data))
                image = self.widget.grab().toImage()
                self.assertEqual((image.width(), image.height()), (420, 924))
                self.assertIsNone(self.widget.p)
        self.assertEqual(len(self.widget.cpu_history), 60)

    def test_unplugged_ssd_keeps_card_and_interface_change_clears_history(self):
        data = snapshot()
        self.widget.apply_snapshot(copy.deepcopy(data))
        data["disks"][1].update(mounted=False, used=None, total=None, percent=None)
        data["iface"] = None
        data["ip"] = None
        data["up"] = data["down"] = 0
        with self.assertNoLogs(NS["LOG"], level="ERROR"):
            self.widget.apply_snapshot(data)
            self.widget.grab()
        self.assertEqual(list(self.widget.up_history), [0])
        self.assertEqual(list(self.widget.down_history), [0])
        self.assertEqual(self.widget.data["disks"][1]["path"], NS["DISKS"][1][0])

    def test_position_stays_on_screen_and_saves(self):
        # The offscreen Qt backend defaults to 800 × 600. Use this desktop's
        # real work area to verify placement of the taller redesign.
        area = QRect(0, 32, 1920, 1048)
        screen = SimpleNamespace(availableGeometry=lambda: area)
        self.widget.move(self.widget.clamped_position(QPoint(1546, 34), screen))
        self.assertGreaterEqual(self.widget.x(), area.left())
        self.assertLessEqual(self.widget.x()+self.widget.width(), area.right()+1)
        self.assertLessEqual(self.widget.y()+self.widget.height(), area.bottom()+1)
        self.widget.save_config()
        data = NS["json"].loads(self.config.read_text())
        self.assertEqual((data["width"], data["height"]), (420, 924))
        self.assertEqual((data["x"], data["y"]), (self.widget.x(), self.widget.y()))


if __name__ == "__main__":
    unittest.main()
