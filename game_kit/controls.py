'''
What the player asks for, whatever the device that asks it. No pygame
here, so tests can drive a character too.
'''

from dataclasses import dataclass


@dataclass(frozen=True)
class Controls:
    '''
    horizontal and vertical are -1, 0 or 1: left and up are -1.
    '''

    horizontal: int = 0
    vertical: int = 0
    fast: bool = False
    jump: bool = False

    def __post_init__(self):
        if self.horizontal not in (-1, 0, 1) or self.vertical not in (-1, 0, 1):
            raise ValueError('a direction is -1, 0 or 1')
