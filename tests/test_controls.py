import unittest

from game_kit.controls import Controls


class ControlsTest(unittest.TestCase):
    def test_a_direction_that_does_not_exist_is_refused(self):
        with self.assertRaises(ValueError):
            Controls(horizontal=2)
