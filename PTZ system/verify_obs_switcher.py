import sys
import unittest
import pathlib

sys.path.insert(0, str(pathlib.Path(r'c:/xampp/htdocs/PTZ system')))

from test_obs_switcher import OBSSwitcherTests

suite = unittest.defaultTestLoader.loadTestsFromTestCase(OBSSwitcherTests)
result = unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(0 if result.wasSuccessful() else 1)
