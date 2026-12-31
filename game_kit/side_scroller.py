'''
A character seen from the side that runs, jumps and falls.
'''

import math

from game_kit.facing import Facing


class SideScrollerCharacter:
    '''
    Speeds in pixels per second, gravity in pixels per second squared and
    jump_height in pixels. The jump's speed comes from its height, so
    gravity can change and the same ledges stay within reach.
    '''

    def __init__(self, body, speed=110, jump_height=40, gravity=900, max_fall_speed=400):
        if min(speed, jump_height, gravity, max_fall_speed) <= 0:
            raise ValueError('the speeds, the jump and the gravity are above 0')

        self.body = body
        self.speed = speed
        self.gravity = gravity
        self.max_fall_speed = max_fall_speed
        self.jump_speed = math.sqrt(2 * gravity * jump_height)

        self.fall_speed = 0.0
        self.on_ground = False
        self.facing = Facing.RIGHT
        self.jump_was_held = False

    def update(self, elapsed, controls, tiles):
        '''
        Advances it by elapsed seconds. Returns whether it jumped, for a sound
        or an effect.
        '''
        if controls.horizontal:
            self.facing = Facing.LEFT if controls.horizontal < 0 else Facing.RIGHT

        # A key kept down jumps once.
        jumped = controls.jump and not self.jump_was_held and self.on_ground
        self.jump_was_held = controls.jump

        if jumped:
            self.fall_speed = -self.jump_speed

        # The mean of the speeds before and after the step: the height of
        # the jump doesn't depend on how long a step is.
        before = self.fall_speed
        self.fall_speed = min(self.max_fall_speed, self.fall_speed + self.gravity * elapsed)
        distance = (before + self.fall_speed) / 2 * elapsed

        _, stopped = self.body.move(controls.horizontal * self.speed * elapsed, distance, tiles)
        self.on_ground = stopped and distance > 0

        if stopped:
            self.fall_speed = 0.0

        return jumped
