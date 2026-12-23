import io
import struct
import unittest

from tools.inspect_disc import ELF, config, inspect


def program(extra=b""):
    return ELF.ljust(16, b"\0") + struct.pack("<HHII", 2, 8, 1, 0x100008) + bytes(28) + extra


class Disc:
    """The part of the backend's Image that the inspector uses."""
    def __init__(self, files, cut=0):
        data, self.entries = b"", []
        for name, content in files:
            self.entries.append((name, None, len(data) // 2048, len(content)))
            data += content.ljust((len(content) + 2047) // 2048 * 2048, b"\0")
        data = data[:len(data) - cut]
        self.file, self.size = io.BytesIO(data), len(data)

    def files(self):
        return iter(self.entries)


CNF = b"BOOT2 = cdrom0:\\SLPM_658.97;1\r\nVER = 1.00\r\nVMODE = NTSC\r\n"


class InspectorChecks(unittest.TestCase):
    def test_expected_disc(self):
        found = inspect(Disc([("SYSTEM.CNF", CNF), ("SLPM_658.97", program(b"BISLPM-65897")),
                              ("IOP/PADMAN.IRX", program())]))
        self.assertTrue(found["expected_disc"])
        self.assertEqual((found["entry"], found["save_ids"]), ("0x00100008", ["SLPM-65897"]))
        self.assertEqual([m["path"] for m in found["modules"]], ["IOP/PADMAN.IRX"])

    def test_selector_is_reported_and_not_taken_for_the_game(self):
        found = inspect(Disc([("SYSTEM.CNF", CNF.replace(b"SLPM_658.97", b"LOADER.00")),
                              ("LOADER.00", program()), ("ENG.00", program(b"BISLPM-65897"))]))
        self.assertIsNone(found["serial"])
        self.assertFalse(found["expected_disc"])
        self.assertEqual([p["path"] for p in found["programs"]], ["LOADER.00", "ENG.00"])

    def test_truncated_archive_is_listed(self):
        found = inspect(Disc([("SYSTEM.CNF", CNF), ("SLPM_658.97", program()), ("DATA.BIN", b"x" * 4096)], cut=2048))
        self.assertEqual(found["truncated"], ["DATA.BIN"])

    def test_missing_program_and_ps1_disc_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "SLPM_658.97"):
            inspect(Disc([("SYSTEM.CNF", CNF)]))
        with self.assertRaisesRegex(ValueError, "PS2 program"):
            config("BOOT = cdrom:\\SLPS_000.01;1")


if __name__ == "__main__":
    unittest.main()
