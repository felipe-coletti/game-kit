import tempfile
import unittest
from pathlib import Path

import pygame

from game_kit.controls import Controls
from scenes import side_scroller, top_down


STEP = 1 / 60


class ScenesTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'settings.json'
        pygame.init()
        self.addCleanup(pygame.quit)

    def open(self, module):
        return module.make_scene(self.path)

    def press(self, scene, *keys):
        for key in keys:
            scene.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))
            scene.draw()

    def test_the_top_down_character_crosses_the_corridor(self):
        scene = self.open(top_down)
        scene.character.body.x, scene.character.body.y = 98, 150

        for _ in range(240):
            scene.step(scene.character, STEP, Controls(vertical=1), scene.tiles)

        self.assertGreater(scene.character.body.y, 17 * 16)

    def test_the_side_scroller_climbs_out_of_the_pit(self):
        scene = self.open(side_scroller)
        body = scene.character.body
        body.x, body.y = 30.5 * 16, 17 * 16

        # Jumping again and again toward the steps, on the left.
        for number in range(600):
            scene.step(scene.character, STEP, Controls(horizontal=-1, jump=number % 2 == 0), scene.tiles)

            if body.x < 26 * 16 and scene.character.on_ground:
                break

        self.assertLessEqual(body.y + body.height, 14 * 16)

    def test_the_scene_waits_behind_the_menus(self):
        for module in (top_down, side_scroller):
            scene = self.open(module)
            start = scene.character.body.x
            right = Controls(horizontal=1)

            scene.advance(0.2, right)
            self.assertEqual(scene.character.body.x, start)

            self.press(scene, pygame.K_RETURN)
            scene.advance(0.2, right)
            paused_at = scene.character.body.x
            self.assertGreater(paused_at, start)

            # Paused, then in the settings, then back to the game.
            for key in (pygame.K_ESCAPE, pygame.K_DOWN, pygame.K_RETURN, pygame.K_ESCAPE):
                self.press(scene, key)
                scene.advance(0.2, right)
                self.assertEqual(scene.character.body.x, paused_at)

            self.press(scene, pygame.K_ESCAPE)
            scene.advance(0.2, right)
            self.assertGreater(scene.character.body.x, paused_at)

    def test_playing_from_the_main_menu_starts_over(self):
        scene = self.open(top_down)
        start = scene.character.body.x
        self.press(scene, pygame.K_RETURN)
        scene.advance(0.2, Controls(horizontal=1))

        self.press(scene, pygame.K_ESCAPE, pygame.K_DOWN, pygame.K_DOWN, pygame.K_RETURN)
        self.press(scene, pygame.K_RETURN)

        self.assertEqual(scene.menus, [])
        self.assertEqual(scene.character.body.x, start)

    def test_quit_ends_the_scene(self):
        scene = self.open(top_down)
        self.press(scene, pygame.K_UP, pygame.K_RETURN)

        self.assertFalse(scene.running)

    def test_a_new_window_size_is_applied_and_kept(self):
        scene = self.open(top_down)
        self.press(scene, pygame.K_DOWN, pygame.K_RETURN, pygame.K_DOWN, pygame.K_RIGHT)

        self.assertEqual(scene.screen.get_size(), (1280, 720))
        self.assertEqual(self.open(top_down).screen.get_size(), (1280, 720))

    def test_damaged_settings_are_told_in_the_main_menu(self):
        self.path.write_text('{')

        self.assertIn('settings not read', self.open(top_down).menus[0].problem)
