import math
import unittest

from game_kit.controls import Controls
from game_kit.facing import Facing
from game_kit.tiles import Body, TileMap
from game_kit.top_down import TopDownCharacter


STEP = 1 / 60
FIELD = TileMap(['.' * 40] * 20, 16)


class TopDownTest(unittest.TestCase):
    def walk(self, controls, steps=60):
        character = TopDownCharacter(Body(300, 150, 12, 12), speed=60)

        for _ in range(steps):
            character.update(STEP, controls, FIELD)

        return character, math.hypot(character.body.x - 300, character.body.y - 150)

    def test_a_diagonal_is_as_fast_as_a_straight_line(self):
        self.assertAlmostEqual(self.walk(Controls(horizontal=1))[1], 60)
        self.assertAlmostEqual(self.walk(Controls(horizontal=1, vertical=1))[1], 60)

    def test_it_runs_with_fast(self):
        self.assertAlmostEqual(self.walk(Controls(vertical=-1, fast=True))[1], 120)

    def test_it_faces_where_it_walks_and_sideways_on_a_diagonal(self):
        self.assertIs(self.walk(Controls(vertical=-1))[0].facing, Facing.UP)
        self.assertIs(self.walk(Controls(horizontal=-1, vertical=1))[0].facing, Facing.LEFT)

    def test_it_stands_when_it_stops_and_keeps_facing(self):
        character, _ = self.walk(Controls(horizontal=1), steps=12)
        self.assertNotEqual(character.frame, 0)

        character.update(STEP, Controls(), FIELD)
        self.assertEqual((character.frame, character.facing), (0, Facing.RIGHT))

    def test_a_character_that_can_not_move_is_refused(self):
        with self.assertRaises(ValueError):
            TopDownCharacter(Body(0, 0, 12, 12), speed=0)
