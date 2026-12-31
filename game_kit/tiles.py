'''
A map of solid and empty tiles with bodies that move through it without
entering what is solid. No pygame here: rules only.
'''

import math


class TileMap:
    '''
    Made from rows of text, all of the same length, where '#' is solid and
    '.' is empty. tile_size is in whole pixels. Outside the map everything
    is solid, so nothing leaves it.
    '''

    def __init__(self, rows, tile_size):
        if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
            raise ValueError('a map needs rows, all of the same length')

        if set(''.join(rows)) - set('#.'):
            raise ValueError("a map is made of '#' and '.'")

        if not (isinstance(tile_size, int) and tile_size > 0):
            raise ValueError('a tile needs a size in whole pixels')

        self.rows = tuple(rows)
        self.tile_size = tile_size
        self.columns = len(rows[0])
        self.size = (self.columns * tile_size, len(rows) * tile_size)

    def solid(self, column, row):
        '''
        Whether the tile of a column and a row is solid.
        '''
        if 0 <= column < self.columns and 0 <= row < len(self.rows):
            return self.rows[row][column] == '#'

        return True


class Body:
    '''
    A rectangle, in pixels, placed by its top-left corner. Its size is in
    whole pixels, so its edges can rest exactly on those of a tile.
    '''

    def __init__(self, x, y, width, height):
        if not (isinstance(width, int) and isinstance(height, int) and width > 0 and height > 0):
            raise ValueError('a body needs a size in whole pixels')

        self.x = x
        self.y = y
        self.width = width
        self.height = height

    @property
    def center(self):
        '''
        The point in the middle, in pixels.
        '''
        return self.x + self.width / 2, self.y + self.height / 2

    def move(self, horizontal, vertical, tiles):
        '''
        Moves sideways, then up or down, stopping at what is solid, so it
        slides along walls. Returns whether each of the two was stopped.
        '''
        self.x, stopped_sideways = _slide(
            self.x,
            self.width,
            horizontal,
            tiles.tile_size,
            lambda column: any(tiles.solid(column, row) for row in _covered(self.y, self.height, tiles.tile_size)),
        )
        self.y, stopped_upright = _slide(
            self.y,
            self.height,
            vertical,
            tiles.tile_size,
            lambda row: any(tiles.solid(column, row) for column in _covered(self.x, self.width, tiles.tile_size)),
        )

        return stopped_sideways, stopped_upright


def _covered(start, length, tile_size):
    return range(math.floor(start / tile_size), math.ceil((start + length) / tile_size))


def _slide(start, length, distance, tile_size, blocked):
    '''
    Moves a span along one axis up to the first blocked line of tiles it
    would enter. Every line on the way is looked at, so a fast body does
    not jump over a wall. Returns the new start and whether it stopped.
    '''
    covered = _covered(start, length, tile_size)
    reached = _covered(start + distance, length, tile_size)

    if distance > 0:
        for line in range(covered.stop, reached.stop):
            if blocked(line):
                return line * tile_size - length, True

    elif distance < 0:
        for line in range(covered.start - 1, reached.start - 1, -1):
            if blocked(line):
                return (line + 1) * tile_size, True

    return start + distance, False
