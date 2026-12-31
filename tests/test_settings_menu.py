import unittest

import pygame

from game_kit.settings import Settings
from game_kit.settings_menu import SETTING_ROWS, SettingsMenu


class SettingsMenuTest(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.addCleanup(pygame.quit)
        self.saved = []
        self.menu = SettingsMenu(Settings(), self.saved.append)

    def press(self, key):
        return self.menu.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))

    def select(self, label):
        self.menu.rows.selected = [row.label for row in SETTING_ROWS].index(label)

    def test_an_arrow_changes_and_keeps_a_setting(self):
        self.select('Volume')

        self.assertTrue(self.press(pygame.K_LEFT))
        self.assertEqual(self.menu.settings.volume, 0.9)
        self.assertEqual(self.saved, [Settings(volume=0.9)])

    def test_an_arrow_stops_at_full_and_a_click_goes_back_to_silence(self):
        self.select('Volume')
        self.assertFalse(self.press(pygame.K_RIGHT))

        self.menu.draw(pygame.Surface((960, 640)))
        position = self.menu.rows.areas[self.menu.rows.selected].center
        click = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=position)
        self.assertTrue(self.menu.handle_event(click))
        self.assertEqual(self.menu.settings.volume, 0.0)

    def test_a_setting_that_does_not_apply_does_not_change(self):
        self.select('Screen')
        self.press(pygame.K_RIGHT)
        self.select('Window size')

        self.assertFalse(self.press(pygame.K_RIGHT))

    def test_a_change_that_is_not_saved_is_undone_and_shown(self):
        def fail(settings):
            raise OSError(28, 'No space left on device')

        self.menu.save = fail
        self.select('Volume')

        self.assertFalse(self.press(pygame.K_LEFT))
        self.assertEqual(self.menu.settings, Settings())
        self.assertIn('No space left', self.menu.problem)

    def test_escape_closes_it(self):
        self.press(pygame.K_ESCAPE)

        self.assertFalse(self.menu.open)
