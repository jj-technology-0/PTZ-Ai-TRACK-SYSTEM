import unittest
from unittest.mock import Mock

from obs_switcher import OBSSwitcher


class OBSSwitcherTests(unittest.TestCase):
    def test_switch_scene_falls_back_to_closest_matching_scene(self):
        switcher = OBSSwitcher()
        switcher.client = Mock()
        switcher.available_scenes = ["Camera B Left Angle", "Camera A Master Shot"]

        switcher.switch_scene("Cam B - Left Angle")

        switcher.client.set_current_program_scene.assert_called_once_with("Camera B Left Angle")


if __name__ == "__main__":
    unittest.main()
