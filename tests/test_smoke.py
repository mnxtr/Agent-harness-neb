import unittest

import neb


class PackageSmokeTest(unittest.TestCase):
    def test_version(self):
        self.assertEqual(neb.__version__, "0.1.0")


if __name__ == "__main__":
    unittest.main()
