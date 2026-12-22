"""Run with python -B -m unittest discover -s examples -v from the repository root."""

import io
import json
import struct
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

import inspect_e6 as e6


class FrameTest(unittest.TestCase):
    def test_native_reference(self):
        data = b"\x11" * 28800
        self.assertEqual(e6.inspect_frame("e6n4", data)["begin_hex"], "010100000080700000d9275b77")
        self.assertEqual(e6.inspect_frame("e6n4", data, save=True)["begin_hex"], "090100000080700000d9275b7702")

    def test_three_formats(self):
        self.assertEqual(set(e6.FORMATS), {"e6n4", "e6f6", "e6q9"})
        for name, code, size, crc in (("e6n4", 2, 28800, "775b27d9"),
                                      ("e6f6", 3, 43200, "df735581"),
                                      ("e6q9", 5, 64800, "b5ff5789")):
            data = b"\x11" * size if code == 2 else bytes(size)
            for save in (False, True):
                value = e6.inspect_frame(name, data, tx=0x12345678, save=save)
                self.assertEqual(value["crc32"], crc)
                raw = bytes.fromhex(value["begin_hex"])
                op = 9 if save else 1 if code == 2 else 4
                self.assertEqual(struct.unpack("<BIII", raw[:13]), (op, 0x12345678, size, int(crc, 16)))
                self.assertEqual(raw[13:], b"" if op == 1 else bytes([code]))
            for bad in (data[:-1], data+b"\x00"):
                with self.assertRaises(ValueError):
                    e6.inspect_frame(name, bad)

    def test_bad_frame(self):
        for byte in (0x40, 0x04, 0x70, 0x0F):
            with self.assertRaisesRegex(ValueError, "invalid color"):
                e6.inspect_frame("e6n4", bytes(28799)+bytes([byte]))
        for tx in (-1, 0, 1 << 32):
            with self.assertRaises(ValueError):
                e6.inspect_frame("e6f6", bytes(43200), tx)
        with self.assertRaises(ValueError):
            e6.inspect_frame("unknown", b"")
        with self.assertRaisesRegex(ValueError, "CRC mismatch"):
            e6.inspect_frame("e6q9", bytes(64800), expected_crc=1)


class StatusTest(unittest.TestCase):
    def test_holes_and_battery(self):
        s = e6.parse_status(e6.sample_status())
        self.assertTrue(s["lutLoaded"] and s["vin"])
        self.assertEqual((s["state"], s["error"], s["curSlot"]), ("DONE", 0, -1))
        self.assertEqual((s["stored"], s["slotCap"], s["playlist"]), (2, 10, [9, 0]))
        self.assertEqual((s["battery"], s["batteryMv"], s["chgStat"]), (85, 4050, 2))
        self.assertEqual(s["slots"][9], {"index": 9, "format": "e6f6", "crc32": "df735581"})
        self.assertIsNone(s["slots"][8]["format"])

    def test_all_lengths(self):
        for n in range(11):
            body = struct.pack("<4BII2BH4B", 1, 5, 13, 1, 64800, 3, 255, 16, 0, 10, 9, 10, 0)
            order = bytes(reversed(range(n)))
            b = body + struct.pack("<BI", 5, 0x12345678) * 10 + bytes([n]) + order
            self.assertEqual(len(b), 71+n)
            s = e6.parse_status(b)
            self.assertEqual((s["curSlot"], s["error"], s["battery"]), (9, 13, -1))
            self.assertTrue(s["shutdownPending"])
            self.assertEqual(s["playlist"], list(order))

    def test_bad_status(self):
        sample = e6.sample_status()
        for bad in (bytes(12), bytes(70), bytes(82), sample[:-1], sample+b"\x00"):
            with self.assertRaises(ValueError):
                e6.parse_status(bad)
        for i, value in ((0, 2), (1, 6), (12, 101), (16, 3), (17, 4), (18, 6),
                         (19, 1), (20, 4), (26, 1), (70, 11), (71, 0), (72, 10)):
            bad = bytearray(sample)
            bad[i] = value
            with self.assertRaises(ValueError):
                e6.parse_status(bad)


class CommandTest(unittest.TestCase):
    def test_playlist(self):
        self.assertEqual(e6.playlist([]).hex(), "0d0000000000")
        self.assertEqual(e6.playlist(range(9, -1, -1)).hex(), "0d000000000a09080706050403020100")
        for bad in ([9, 9], [10], [-1], range(11)):
            with self.assertRaises(ValueError):
                e6.playlist(bad)

    def test_nav(self):
        for name, slot, arg in (("prev", None, 0), ("next", None, 1),
                                ("show", 9, 0x19), ("delete", 0, 0x20)):
            self.assertEqual(e6.nav(name, slot), bytes([7, 0, 0, 0, 0, arg]))
        for name, slot in (("show", 10), ("next", 0), ("delete", None)):
            with self.assertRaises(ValueError):
                e6.nav(name, slot)

    def test_thumbnail(self):
        self.assertEqual(e6.thumb_select(9, 400).hex(), "0c00000000099001")
        self.assertEqual(e6.thumb_chunk(b"\0\0")["total"], 0)
        self.assertEqual(e6.thumb_chunk(struct.pack("<H", 417)+bytes(400))["next_offset"], 400)
        self.assertIsNone(e6.thumb_chunk(struct.pack("<H", 417)+bytes(17), 400)["next_offset"])
        for data in (b"\x00", b"\x02\x00", bytes(3), b"\xff\xff\x01", bytes(403)):
            with self.assertRaises(ValueError):
                e6.thumb_chunk(data)
        for idx, off in ((10, 0), (-1, 0), (0, -1), (9, 3800)):
            with self.assertRaises(ValueError):
                e6.thumb_select(idx, off)

    def test_cli(self):
        for args in (["sample"], ["frame", "e6n4", "demo.bin", "--save"],
                     ["sample-status"], ["status", e6.sample_status().hex()],
                     ["playlist", "9", "0"], ["nav", "show", "9"], ["thumb", "0", "--reply", "0000"]):
            with patch("sys.argv", ["inspect_e6.py", *args]), \
                    patch.object(e6.Path, "open", return_value=io.BytesIO(b"\x11"*28800)), \
                    redirect_stdout(io.StringIO()) as output:
                e6.main()
            self.assertIsInstance(json.loads(output.getvalue()), dict)
        with patch("sys.argv", ["inspect_e6.py", "status", "xyz"]), \
                redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            e6.main()
        self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
