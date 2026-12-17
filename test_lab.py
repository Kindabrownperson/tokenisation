import unittest
from lab import DemoBPE, measure, merge, pack, unpack


class Tests(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(merge([1, 1, 1], (1, 1), 2), [2, 1])

    def test_tokens(self):
        codec = DemoBPE()
        for s in ['', '£🌍', 'if x > 0:\n    print(x)\n', 'x=y+7^x']:
            self.assertEqual(b''.join(p for _, p in measure(codec, s)), s.encode())

    def test_compression(self):
        for s in ['', '£🌍', 'print(x)\n' * 100]:
            self.assertEqual(unpack(pack(s)), s)
