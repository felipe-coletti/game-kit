'''
Reads the controls from the keyboard.
'''

import pygame

from game_kit.controls import Controls


UP_KEYS = (pygame.K_w, pygame.K_UP)
DOWN_KEYS = (pygame.K_s, pygame.K_DOWN)
LEFT_KEYS = (pygame.K_a, pygame.K_LEFT)
RIGHT_KEYS = (pygame.K_d, pygame.K_RIGHT)
FAST_KEYS = (pygame.K_LSHIFT, pygame.K_RSHIFT)
JUMP_KEYS = (pygame.K_SPACE, *UP_KEYS)


def read_keyboard(keys):
    '''
    The controls held in what pygame.key.get_pressed() gives. Opposite
    keys cancel out.
    '''

    def held(options):
        return any(keys[key] for key in options)

    return Controls(
        horizontal=held(RIGHT_KEYS) - held(LEFT_KEYS),
        vertical=held(DOWN_KEYS) - held(UP_KEYS),
        fast=held(FAST_KEYS),
        jump=held(JUMP_KEYS),
    )
