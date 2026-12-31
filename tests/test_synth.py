import unittest

from game_kit.synth import SAMPLE_RATE, mix, noise, to_bytes, tone


class SynthTest(unittest.TestCase):
    def test_a_tone_lasts_its_time_and_stays_in_range(self):
        samples = tone(440, 0.5, volume=0.5)

        self.assertEqual(len(samples), SAMPLE_RATE // 2)
        self.assertLessEqual(max(abs(s) for s in samples), 0.5 + 1e-9)

    def test_noise_comes_from_its_own_seed(self):
        self.assertEqual(noise(0.1, seed=3), noise(0.1, seed=3))
        self.assertNotEqual(noise(0.1, seed=3), noise(0.1, seed=4))

    def test_a_sound_that_does_not_exist_is_refused(self):
        for make in (
            lambda: tone(440, 0),
            lambda: tone(-1, 0.1),
            lambda: tone(440, 0.1, slide=0),
            lambda: noise(0.1, smooth=1),
        ):
            with self.assertRaises(ValueError):
                make()

    def test_parts_mixed_together(self):
        mixed = mix(tone(440, 0.1), (0.1, tone(660, 0.1)))

        self.assertEqual(len(mixed), int(0.1 * SAMPLE_RATE) * 2)

    def test_samples_are_clipped_to_16_bits(self):
        self.assertEqual(len(to_bytes([2.0, -2.0, 0.0])), 6)
