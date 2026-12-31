# Game Kit

Ready-made parts for games in Python with [pygame-ce](https://pyga.me). Each module in `game_kit/` is a part. It says in its own text what it does and what it expects.

## Trying the parts

Each character has a scene to try it in, with sound, a main menu and a pause menu behind Esc:

```bash
git clone https://github.com/felipe-coletti/game-kit
cd game-kit
pip install -r requirements.txt
python -m scenes.top_down
python -m scenes.side_scroller
```

The scenes are drawn with plain shapes: the parts come without art.

## Using them in a game

```bash
pip install "git+https://github.com/felipe-coletti/game-kit@<commit>"
```

```python
import pygame

from game_kit.keyboard import read_keyboard
from game_kit.tiles import Body, TileMap
from game_kit.top_down import TopDownCharacter

tiles = TileMap(('........', '...##...', '........'), tile_size=16)
player = TopDownCharacter(Body(8, 8, 12, 12))

# On each step of the game:
player.update(1 / 60, read_keyboard(pygame.key.get_pressed()), tiles)
```

The game draws the character: `body` says where it is, `facing` and `frame` which sprite to show.

## Decisions

- **Parts come from games:** a part comes in when a game needed it, not before.
- **Two exceptions:** the tile collisions and the side-scroller character are tested, but no game has used them: the speeds and the height of the jump are starting points to tune.
- **Characters take controls, not keys:** the keyboard is read in one place, apart from the rules. Tests drive a character without a window. Another device only has to fill in the same `Controls`.
- **Time comes in as a parameter:** no part reads the clock. With a fixed step, the same controls always give the same movement.
- **Problems are told, not hidden:** without a sound device a game runs silent and settings that can't be read take their defaults. Neither keeps it from opening. Both say what went wrong, for the game to show.
- **One exact version of pygame-ce and Python 3.13 or later:** the tests run on that version of pygame-ce and on Python 3.13. A game that uses the parts takes the same pygame-ce.

## Checks

```bash
pip install -r requirements.txt -r requirements-dev.txt
python -m unittest
ruff check
ruff format --check
```

The tests need no window or sound device.

## License

[MIT](LICENSE)
