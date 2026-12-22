"""Run with python -m unittest discover -s tests. No CAD applications required."""
import ast
from pathlib import Path
import struct
import unittest
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
USB = (0x1209, 0x4F54)
ELRS = (0x303A, 0x1001)
DONGLE = "RadioMaster Wireless Joystick"


def load_helpers(path):
    tree = ast.parse((ROOT / path).read_text())
    compile(tree, path, "exec")
    tree.body = [n for n in tree.body if isinstance(n, ast.FunctionDef)
                 and n.name in ("find_radio", "decode_classic")]
    ns = {"struct": struct}
    exec(compile(tree, path, "exec"), ns)
    return ns["find_radio"], ns["decode_classic"]


def joystick(name, usage=4, page=1):
    return dict(product_string=name, usage=usage, usage_page=page, path=b"radio")


class RadioTests(unittest.TestCase):
    def test_discovery(self):
        for path in ("freecad/RadioMaster.FCMacro", "blender/gx_fpv/__init__.py"):
            find, _ = load_helpers(path)
            hid = Mock()
            devices = {ELRS: [joystick(DONGLE, 5)]}
            hid.enumerate.side_effect = lambda v, p: devices.get((v, p), [])
            for name in ("RadioMaster GX10 Joystick", "Other brand", None, ""):
                with self.subTest(path=path, name=name):
                    devices[USB] = [joystick(name, 6), joystick(name, 5)]
                    self.assertEqual(find(hid), (b"radio", "EdgeTX USB"))
            devices[USB] = [joystick(None, 4)]
            self.assertEqual(find(hid)[1], "EdgeTX USB")
            devices[USB] = [joystick(None, 6), joystick(None, 4, 13)]
            self.assertEqual(find(hid)[1], "TinyUSB wireless")
            devices[ELRS] = [joystick("Other ESP32")]
            with self.assertRaises(OSError):
                find(hid)

    def test_reports(self):
        for path in ("freecad/RadioMaster.FCMacro", "blender/gx_fpv/__init__.py"):
            _, decode = load_helpers(path)
            packet = struct.pack("<3B8H", 1, 0, 128, 0, 1024, 2047, 512, 0, 1024, 0, 0)
            mask, axes = decode(list(packet))
            self.assertEqual(mask, 0x800001)
            self.assertEqual(axes, [-1, 0, 1023/1024, -.5, -1, 0, -1, -1])
            boxer = bytes.fromhex("00 00 00 00 00 00 04 01 04 04 04 00 08 00 00 00 00 00 00 5a")
            self.assertEqual(decode(boxer), decode(boxer[:-1]))
            self.assertEqual(decode(boxer)[1][4], 1)
            for bad in (packet[:-1], packet+bytes(2), packet[:-2]+bytes([1,8])):
                with self.assertRaises(OSError):
                    decode(bad)
