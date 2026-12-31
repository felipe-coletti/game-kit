'''
Tries the side-scroller character: python -m scenes.side_scroller
'''

import pygame

from game_kit.facing import Facing
from game_kit.side_scroller import SideScrollerCharacter
from game_kit.synth import tone
from game_kit.tiles import Body, TileMap
from scenes.scene import Scene, play


TILE_SIZE = 16

# Steps, ledges two tiles apart, a pit with steps out, a low ceiling and
# a wall too tall to jump at the end.
ROWS = (
    '############################################################',
    '#..........................................................#',
    '#..........................................................#',
    '#..........................................................#',
    '#.....................####...............................#.#',
    '#........................................................#.#',
    '#.................####...................................#.#',
    '#......................................########..........#.#',
    '#.............####.....................########..........#.#',
    '#......................................########..........#.#',
    '#.........####.........................########..........#.#',
    '#................................##......................#.#',
    '#.......#.......................###......................#.#',
    '#......##......................####......................#.#',
    '###########################.....############################',
    '############################....############################',
    '#############################...############################',
    '##############################..############################',
    '############################################################',
)

BODY_COLOR = (110, 200, 220)
EYE_COLOR = (30, 30, 36)


def step(character, elapsed, controls, tiles):
    '''
    A jump makes a sound.
    '''
    return 'jump' if character.update(elapsed, controls, tiles) else None


def draw(surface, character, x, y):
    '''
    Draws the character with its top-left corner at x and y.
    '''
    # It stretches in the air.
    stretch = 0 if character.on_ground else 1
    pygame.draw.rect(surface, BODY_COLOR, (x + stretch, y - stretch, 12 - 2 * stretch, 14 + stretch))
    pygame.draw.rect(surface, EYE_COLOR, (x + (2 if character.facing is Facing.LEFT else 8), y + 4, 2, 3))


def make_scene(path=None):
    '''
    The scene, with its settings kept at path or in the player's folder.
    '''
    return Scene(
        title='Game Kit - Side Scroller',
        hint='A and D or arrows run · Space, W or up jumps · Esc pauses',
        tiles=TileMap(ROWS, TILE_SIZE),
        make_character=lambda: SideScrollerCharacter(Body(40, 210, 12, 14)),
        effects={'jump': tone(300, 0.12, volume=0.2, slide=2.0)},
        step=step,
        draw=draw,
        path=path,
    )


if __name__ == '__main__':
    play(make_scene)
