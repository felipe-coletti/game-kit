import unittest
from collections import defaultdict

import pygame

from game_kit.controls import Controls
from game_kit.keyboard import read_keyboard


class KeyboardTest(unittest.TestCase):
    def read(self, *held):
        return read_keyboard(defaultdict(bool, {key: True for key in held}))

    def test_arrows_and_letters_do_the_same(self):
        self.assertEqual(self.read(pygame.K_a), self.read(pygame.K_LEFT))
        self.assertEqual(self.read(pygame.K_LEFT).horizontal, -1)
        self.assertEqual(self.read(pygame.K_DOWN).vertical, 1)

    def test_opposite_keys_cancel_out(self):
        self.assertEqual(self.read(pygame.K_a, pygame.K_d), Controls())
