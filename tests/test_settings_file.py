import tempfile
import unittest
from pathlib import Path

from game_kit.settings import WINDOW_SIZES, Settings
from game_kit.settings_file import load_settings, save_settings, settings_path


class SettingsFileTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'game' / 'settings.json'

    def test_saved_settings_are_loaded_back(self):
        settings = Settings(fullscreen=True, window_size=WINDOW_SIZES[2], volume=0.3, music_on=False)
        save_settings(self.path, settings)

        self.assertEqual(load_settings(self.path), (settings, []))

    def test_without_a_file_they_are_the_defaults(self):
        self.assertEqual(load_settings(self.path), (Settings(), []))

    def test_a_file_not_understood_gives_the_defaults_and_says_so(self):
        self.path.parent.mkdir()

        for text in ('{', '[]', '"volume"', '\x00'):
            self.path.write_text(text)
            settings, problems = load_settings(self.path)

            self.assertEqual(settings, Settings())
            self.assertEqual(len(problems), 1)

    def test_a_setting_not_understood_falls_back_alone(self):
        self.path.parent.mkdir()
        self.path.write_text(
            '{"window_size": [1, 2], "volume": 7, "effects_volume": 0.5, "music_volume": NaN, "music_on": 1}'
        )
        settings, problems = load_settings(self.path)

        self.assertEqual(settings, Settings(effects_volume=0.5))
        self.assertEqual(len(problems), 4)

    def test_an_unknown_setting_is_told(self):
        self.path.parent.mkdir()
        self.path.write_text('{"brightness": 1}')

        self.assertEqual(load_settings(self.path), (Settings(), ['setting not read: brightness is unknown']))

    def test_each_system_has_its_place(self):
        home = Path('home')

        for platform, environment, folder in (
            ('win32', {'APPDATA': 'data'}, Path('data')),
            ('darwin', {}, home / 'Library' / 'Application Support'),
            ('linux', {}, home / '.local' / 'share'),
            ('linux', {'XDG_DATA_HOME': 'data'}, Path('data')),
        ):
            self.assertEqual(settings_path('game', platform, environment, home), folder / 'game' / 'settings.json')
