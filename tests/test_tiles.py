import random
import unittest

from game_kit.tiles import Body, TileMap


ROOM = TileMap(
    (
        '.....',
        '..#..',
        '.....',
    ),
    16,
)


class TilesTest(unittest.TestCase):
    def test_outside_the_map_is_solid(self):
        self.assertTrue(ROOM.solid(-1, 0) and ROOM.solid(5, 0) and ROOM.solid(0, 3))
        self.assertFalse(ROOM.solid(0, 0))

    def test_uneven_rows_are_refused(self):
        for rows in ((), ('',), ('..', '.')):
            with self.assertRaises(ValueError):
                TileMap(rows, 16)

    def test_a_map_that_can_not_exist_is_refused(self):
        for rows, tile_size in (('.x',), 16), (('..',), 0), (('..',), 1.5):
            with self.assertRaises(ValueError):
                TileMap(rows, tile_size)

    def test_a_body_stops_at_the_edge_of_a_wall(self):
        body = Body(0, 18, 12, 12)

        self.assertEqual(body.move(50, 0, ROOM), (True, False))
        self.assertEqual(body.x, 32 - 12)

    def test_a_fast_body_does_not_jump_over_a_wall(self):
        body = Body(0, 18, 12, 12)
        body.move(1000, 0, ROOM)

        self.assertEqual(body.x, 32 - 12)

    def test_a_body_slides_along_a_wall(self):
        body = Body(20, 18, 12, 12)

        self.assertEqual(body.move(5, 3, ROOM), (True, False))
        self.assertEqual((body.x, body.y), (20, 21))

    def test_a_body_is_never_inside_a_wall(self):
        generator = random.Random(1)
        body = Body(0, 0, 12, 14)

        for _ in range(5000):
            body.move(generator.uniform(-40, 40), generator.uniform(-40, 40), ROOM)
            corners = ((x, y) for x in (body.x, body.x + 11.999) for y in (body.y, body.y + 13.999))
            self.assertFalse(any(ROOM.solid(int(x // 16), int(y // 16)) for x, y in corners))
