import unittest

from game_kit.settings import Settings


class SettingsTest(unittest.TestCase):
    def test_settings_that_do_not_exist_are_refused(self):
        for wrong in ({'volume': 2}, {'window_size': (1, 2)}, {'music_on': 'yes'}):
            with self.assertRaises(ValueError):
                Settings(**wrong)

    def test_the_levels_follow_the_volume(self):
        settings = Settings(volume=0.5, effects_volume=0.5, music_volume=1.0, music_on=False)

        self.assertEqual((settings.effects_level, settings.music_level), (0.25, 0))
