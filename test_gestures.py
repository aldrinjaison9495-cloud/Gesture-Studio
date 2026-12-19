import unittest
from types import SimpleNamespace
from gestures import SIGNS, classify, pattern


class TestGestures(unittest.TestCase):
    def test_poses(self):
        self.assertEqual(len(SIGNS), 10)
        for bits, label in SIGNS.items():
            for direction in (-1, 1):
                pts = [SimpleNamespace(x=.5, y=.5) for _ in range(21)]
                pts[20].x += .2 * direction
                pts[4].x += direction * (-.2 if bits[0] == '1' else .2)
                for tip, bit in zip((8, 12, 16, 20), bits[1:]):
                    pts[tip].y = .2 if bit == '1' else .8
                self.assertEqual(pattern(pts), bits)
                self.assertEqual(classify(pattern(pts)), (label, bits.count('1')))
        self.assertEqual(classify('00111'), ('Unknown', 3))
