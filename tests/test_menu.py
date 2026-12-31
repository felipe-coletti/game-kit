import unittest

import pygame

from game_kit.menu import BACKGROUND_COLOR, Menu


class MenuTest(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.addCleanup(pygame.quit)
        self.screen = pygame.Surface((960, 640))
        self.menu = Menu('Title', {'Play': 'play', 'Quit': 'quit'})

    def press(self, key):
        return self.menu.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))

    def test_the_arrows_select_and_enter_chooses(self):
        self.assertEqual(self.press(pygame.K_RETURN), 'play')
        self.assertIsNone(self.press(pygame.K_DOWN))
        self.assertEqual(self.press(pygame.K_RETURN), 'quit')

        # Past the last comes the first.
        self.press(pygame.K_DOWN)
        self.assertEqual(self.press(pygame.K_RETURN), 'play')

    def test_a_click_chooses_the_row_under_it_only(self):
        self.menu.draw(self.screen)

        def click(position):
            return self.menu.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=position))

        self.assertEqual(click(self.menu.rows.areas[1].center), 'quit')
        self.assertIsNone(click((0, 0)))

    def test_escape_goes_back_where_there_is_a_back(self):
        self.assertIsNone(self.press(pygame.K_ESCAPE))

        self.menu.back = 'resume'
        self.assertEqual(self.press(pygame.K_ESCAPE), 'resume')

    def test_only_a_translucent_menu_lets_the_game_show(self):
        def corner(translucent):
            self.screen.fill((255, 0, 0))
            Menu('Title', {'Play': 'play'}, translucent=translucent).draw(self.screen)
            return tuple(self.screen.get_at((0, 0)))[:3]

        self.assertEqual(corner(False), BACKGROUND_COLOR)
        red, green, _ = corner(True)
        self.assertTrue(BACKGROUND_COLOR[0] < red < 255 and green < red)

    def test_a_menu_without_options_is_refused(self):
        with self.assertRaises(ValueError):
            Menu('Title', {})
