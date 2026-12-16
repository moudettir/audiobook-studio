import tempfile, unittest, wave
from pathlib import Path
from studio.pilot import SAMPLES, inspect_wav
class PilotTests(unittest.TestCase):
    def test_bilingual(self):
        self.assertEqual(set(SAMPLES), {"fr","ar"})
        for clips in SAMPLES.values():
            self.assertEqual(len(clips),2)
            self.assertTrue(all(0<len(t)<300 for t in clips))
    def test_wave_metadata(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"test.wav"
            with wave.open(str(p),"wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000)
                w.writeframes(b"\x01\x00"*8000)
            self.assertEqual(inspect_wav(p)["seconds"],1)
    def test_reject_silence(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"test.wav"
            with wave.open(str(p),"wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000)
                w.writeframes(b"\x00\x00"*8000)
            with self.assertRaises(ValueError): inspect_wav(p)
