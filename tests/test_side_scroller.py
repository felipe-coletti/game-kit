import unittest

from game_kit.controls import Controls
from game_kit.facing import Facing
from game_kit.side_scroller import SideScrollerCharacter
from game_kit.tiles import Body, TileMap


STEP = 1 / 60
FIELD = TileMap(['.' * 40] * 20, 16)
JUMP = Controls(jump=True)


class SideScrollerTest(unittest.TestCase):
    def setUp(self):
        self.character = SideScrollerCharacter(Body(100, 320 - 14, 12, 14), jump_height=40)
        self.update(Controls())

    def update(self, controls, steps=1, elapsed=STEP):
        '''
        How many times it jumped.
        '''
        return sum(self.character.update(elapsed, controls, FIELD) for _ in range(steps))

    def test_it_rests_on_the_ground(self):
        self.update(Controls(), 60)

        self.assertTrue(self.character.on_ground)
        self.assertEqual(self.character.body.y, 320 - 14)

    def test_it_jumps_as_high_as_asked_whatever_the_step(self):
        for elapsed in (1 / 240, 1 / 60, 1 / 30):
            self.update(Controls(), 60)
            lowest = highest = self.character.body.y

            for _ in range(round(1 / elapsed)):
                self.update(JUMP, elapsed=elapsed)
                highest = min(highest, self.character.body.y)

            self.assertAlmostEqual(lowest - highest, 40, delta=0.5)

    def test_a_key_kept_down_jumps_once(self):
        self.assertEqual(self.update(JUMP, 200), 1)
        self.assertTrue(self.character.on_ground)

        self.update(Controls())
        self.assertEqual(self.update(JUMP), 1)

    def test_it_does_not_jump_in_the_air(self):
        self.update(JUMP)
        self.update(Controls(), 5)

        self.assertEqual(self.update(JUMP), 0)

    def test_it_runs_and_faces_where_it_runs(self):
        self.update(Controls(horizontal=-1), 30)

        self.assertIs(self.character.facing, Facing.LEFT)
        self.assertAlmostEqual(self.character.body.x, 100 - 110 / 2)

    def test_a_character_that_can_not_move_is_refused(self):
        with self.assertRaises(ValueError):
            SideScrollerCharacter(Body(0, 0, 12, 14), gravity=-1)
