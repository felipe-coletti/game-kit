'''
What part of the world shows on the screen.
'''

import math


class Camera:
    '''
    Works in native pixels (the sprites' own pixels). The view is drawn
    at native size and then scaled by a whole zoom, which keeps pixel art
    sharp.
    '''

    def __init__(self, screen_size, zoom):
        if not (isinstance(zoom, int) and zoom > 0):
            raise ValueError('a zoom is a whole number above 0')

        self.screen_width, self.screen_height = screen_size
        self.zoom = zoom

        # Top-left corner of the view, in native pixels.
        self.x = 0
        self.y = 0

    @property
    def view_size(self):
        '''
        How much of the world shows, in native pixels.
        '''
        return (math.ceil(self.screen_width / self.zoom), math.ceil(self.screen_height / self.zoom))

    def follow(self, target, world_size):
        '''
        Centers the view on a point, without showing beyond the world's
        edges (a world smaller than the view stays centered).
        '''
        # Whole pixels: fractions would make sprites shimmer.
        self.x, self.y = (
            round(self._clamp(point - view / 2, world, view))
            for point, world, view in zip(target, world_size, self.view_size, strict=True)
        )

    @staticmethod
    def _clamp(value, world_size, view_size):
        if world_size <= view_size:
            return (world_size - view_size) / 2

        return max(0, min(world_size - view_size, value))
