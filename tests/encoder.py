"""Check ADPCM framing, WAV conversion and the checked-in diagnostic clip."""
from pathlib import Path
import runpy
import struct
import sys
import tempfile
import unittest
import wave

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "scripts"))
encoder = runpy.run_path(str(root / "scripts/encode-adpcm.py"))


class EncoderTest(unittest.TestCase):
    def test_blocks(self):
        for count in (1, 2, 255, 256, 257, 511, 512, 513):
            with self.subTest(count=count):
                stream = encoder["encode"]([0] * count)
                blocks, tail = divmod(count, 256)
                expected = b"\0" + (b"\x5f" + bytes(128)) * blocks
                if tail:
                    expected += bytes([0x9F, tail - 1]) + bytes((tail + 1) // 2)
                expected += b"\x01\x00"
                self.assertEqual(stream, expected + bytes(len(expected) % 2))

    def test_wav(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.wav"
            for channels, rate in ((1, 10000), (2, 10000), (2, 8000)):
                with wave.open(str(path), "wb") as wav:
                    wav.setparams((channels, 2, rate, 0, "NONE", ""))
                    wav.writeframes(struct.pack("<4h", 32767, 32765, -32000, 32000))
                read = encoder["wav_samples"]
                if rate != 10000:
                    self.assertRaises(ValueError, read, path)
                elif channels == 2:
                    self.assertEqual(read(path), [32766, 0])
                else:
                    self.assertEqual(list(read(path)), [32767, 32765, -32000, 32000])
                path.write_bytes(path.read_bytes()[:-2])
                self.assertRaises(ValueError, read, path)

    def test_starter(self):
        stream = encoder["encode"](encoder["test_tone"]())
        header = root / "roms/starter/inc/adpcm_test.h"
        self.assertEqual(encoder["c_header"]("pico_test_tone", stream), header.read_text())


if __name__ == "__main__":
    unittest.main()
