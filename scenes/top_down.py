'''
Tries the top-down character: python -m scenes.top_down
'''

import pygame

from game_kit.facing import Facing
from game_kit.synth import noise
from game_kit.tiles import Body, TileMap
from game_kit.top_down import TopDownCharacter
from scenes.scene import Scene, play


TILE_SIZE = 16

# An open room, a corridor one tile wide, corners and a lone pillar.
ROWS = (
    '################################',
    '#..............#...............#',
    '#..............#...............#',
    '#...##....##...#...#########...#',
    '#...##....##...#...#.......#...#',
    '#..................#.......#...#',
    '#..................#...........#',
    '#...##....##...#...#.......#...#',
    '#...##....##...#...#.......#...#',
    '#..............#...#########...#',
    '#..............#...............#',
    '######.#########...............#',
    '#....#.#.......................#',
    '#....#.#......#................#',
    '#....#.#............###........#',
    '#....#.#..............#........#',
    '#......#..............#........#',
    '#..............................#',
    '#..............................#',
    '################################',
)

BODY_COLOR = (240, 200, 90)
EYE_COLOR = (30, 30, 36)
FOOT_COLOR = (150, 110, 40)

# Where the eyes are, by the way it faces; none are seen from behind.
EYES = {Facing.DOWN: ((3, 4), (7, 4)), Facing.LEFT: ((1, 4),), Facing.RIGHT: ((9, 4),), Facing.UP: ()}


def step(character, elapsed, controls, tiles):
    '''
    A footstep sounds each time a foot comes down.
    '''
    before = character.frame
    character.update(elapsed, controls, tiles)

    return 'step' if character.frame != before and character.frame != 0 else None


def draw(surface, character, x, y):
    '''
    Draws the character with its top-left corner at x and y.
    '''
    # Frames 1 and 2 put one foot or the other forward.
    for foot, left in ((1, 1), (2, 7)):
        pygame.draw.rect(surface, FOOT_COLOR, (x + left, y + (10 if character.frame == foot else 9), 4, 3))

    pygame.draw.rect(surface, BODY_COLOR, (x, y, 12, 10))

    for left, top in EYES[character.facing]:
        pygame.draw.rect(surface, EYE_COLOR, (x + left, y + top, 2, 3))


def make_scene(path=None):
    '''
    The scene, with its settings kept at path or in the player's folder.
    '''
    return Scene(
        title='Game Kit - Top Down',
        hint='WASD or arrows walk · Shift runs · Esc pauses',
        tiles=TileMap(ROWS, TILE_SIZE),
        make_character=lambda: TopDownCharacter(Body(40, 24, 12, 12)),
        effects={'step': noise(0.04, volume=0.12, smooth=0.6, decay=50, seed=1)},
        step=step,
        draw=draw,
        path=path,
    )


if __name__ == '__main__':
    play(make_scene)
