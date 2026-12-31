'''
The ways a character can face.
'''

from enum import Enum


class Facing(Enum):
    '''
    A character seen from the side only faces LEFT or RIGHT.
    '''

    DOWN = 'down'
    LEFT = 'left'
    RIGHT = 'right'
    UP = 'up'
