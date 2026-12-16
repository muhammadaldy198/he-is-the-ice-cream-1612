import os
import struct
import subprocess
import sys
import unittest


class EntryGate(unittest.TestCase):
    def test_png_gate(self):
        subprocess.run([sys.executable, 'main.py'], check=True,
                       cwd=os.path.dirname(os.path.abspath(__file__)))
        data = open('/output/entry.png', 'rb').read()
        self.assertTrue(data.startswith(b'\x89PNG\r\n\x1a\n'))
        w, h = struct.unpack('>II', data[16:24])
        self.assertEqual((w, h), (1024, 1024))
        self.assertLessEqual(len(data), 1048576)

    def test_stdlib_only(self):
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                'main.py')).read()
        for mod in ('PIL', 'numpy', 'cv2', 'pygame'):
            self.assertNotIn(mod, src)


if __name__ == '__main__':
    unittest.main()
