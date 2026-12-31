'''
A character seen from above that walks in the four directions and their
diagonals.
'''

import math

from game_kit.facing import Facing


# The walk: standing, one leg, standing, the other. Each entry is the
# frame of the character's sprites to show.
WALK = (0, 1, 0, 2)


class TopDownCharacter:
    '''
    Speed in pixels per second. The body is what collides; facing and
    frame say which sprite to draw.
    '''

    def __init__(self, body, speed=80, fast_multiplier=2, frames_per_second=6):
        if min(speed, fast_multiplier, frames_per_second) <= 0:
            raise ValueError('the speeds of a character are above 0')

        self.body = body
        self.speed = speed
        self.fast_multiplier = fast_multiplier
        self.frames_per_second = frames_per_second
        self.facing = Facing.DOWN
        self.walked = 0.0

    @property
    def frame(self):
        '''
        The frame of the walk to show, 0 when standing.
        '''
        return WALK[int(self.walked * self.frames_per_second) % len(WALK)]

    def update(self, elapsed, controls, tiles):
        '''
        Advances it by elapsed seconds.
        '''
        horizontal, vertical = controls.horizontal, controls.vertical

        if not (horizontal or vertical):
            self.walked = 0.0
            return

        self.facing = _facing(horizontal, vertical)
        self.walked += elapsed

        # A diagonal is no faster than a straight line.
        speed = self.speed * (self.fast_multiplier if controls.fast else 1)
        distance = speed * elapsed / math.hypot(horizontal, vertical)
        self.body.move(horizontal * distance, vertical * distance, tiles)


def _facing(horizontal, vertical):
    # Diagonals face sideways.
    if horizontal:
        return Facing.LEFT if horizontal < 0 else Facing.RIGHT

    return Facing.DOWN if vertical > 0 else Facing.UP
