import unittest

from game_kit.camera import Camera


class CameraTest(unittest.TestCase):
    def test_a_zoom_that_is_not_whole_is_refused(self):
        for zoom in (0, 1.5):
            with self.assertRaises(ValueError):
                Camera((300, 150), zoom)

    def test_it_centers_on_the_target(self):
        camera = Camera((300, 150), zoom=3)
        camera.follow((500, 500), (1000, 1000))

        self.assertEqual((camera.x, camera.y), (450, 475))

    def test_it_stops_at_the_edges_of_the_world(self):
        camera = Camera((300, 150), zoom=3)

        camera.follow((0, 0), (1000, 1000))
        self.assertEqual((camera.x, camera.y), (0, 0))

        camera.follow((1000, 1000), (1000, 1000))
        self.assertEqual((camera.x, camera.y), (900, 950))

    def test_a_world_smaller_than_the_view_is_centered(self):
        camera = Camera((300, 150), zoom=3)
        camera.follow((0, 0), (60, 30))

        self.assertEqual((camera.x, camera.y), (-20, -10))
