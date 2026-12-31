import unittest
import unittest.mock

import pygame

from game_kit.sound import Sound
from game_kit.synth import tone


class SoundTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(pygame.mixer.quit)

    def test_it_plays_at_the_level(self):
        sound = Sound({'beep': tone(440, 1)})
        self.assertEqual(sound.problem, '')

        sound.play('beep', 0)
        self.assertFalse(pygame.mixer.get_busy())

        sound.play('beep', 0.5)
        self.assertTrue(pygame.mixer.get_busy())

    def test_an_unknown_effect_is_an_error(self):
        with self.assertRaises(KeyError):
            Sound({}).play('beep', 1)

    def test_without_a_device_it_is_silent_and_says_so(self):
        with unittest.mock.patch('pygame.mixer.init', side_effect=pygame.error('no device')):
            sound = Sound({'beep': tone(440, 0.1)})

        self.assertIn('no device', sound.problem)
        sound.play('beep', 1)
