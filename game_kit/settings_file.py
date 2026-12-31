'''
Keeps the settings in settings.json, in a folder of the player's own,
apart from the game's files.
'''

import json
from dataclasses import asdict, fields
from pathlib import Path

from game_kit.settings import Settings


def settings_path(app_name, platform, environment, home):
    '''
    Where a system keeps the settings of a game. It takes sys.platform,
    os.environ and Path.home().
    '''
    if platform == 'win32':
        base = Path(environment.get('APPDATA', home))
    elif platform == 'darwin':
        base = home / 'Library' / 'Application Support'
    else:
        base = Path(environment.get('XDG_DATA_HOME', home / '.local' / 'share'))

    return base / app_name / 'settings.json'


def load_settings(path):
    '''
    The saved settings and a list of what could not be read, for the game
    to show. Each part not understood takes its default, so a damaged
    file never keeps the game from opening. No file is no problem: nothing
    was saved yet.
    '''
    try:
        saved = json.loads(path.read_text(encoding='utf-8'))
    except FileNotFoundError:
        return Settings(), []
    except (OSError, ValueError) as error:
        return Settings(), [f'settings not read: {error}']

    if not isinstance(saved, dict):
        return Settings(), ['settings not read: the file holds none']

    understood = {}
    problems = []
    names = {field.name for field in fields(Settings)}

    for name, stored in saved.items():
        if name not in names:
            problems.append(f'setting not read: {name} is unknown')
            continue

        # JSON has no tuples: a size comes back as a list.
        value = tuple(stored) if isinstance(stored, list) else stored

        try:
            Settings(**{name: value})
        except ValueError as error:
            problems.append(f'setting not read: {error}')
        else:
            understood[name] = value

    return Settings(**understood), problems


def save_settings(path, settings):
    '''
    Writes the settings. Raises OSError when they can't be written.
    '''
    path.parent.mkdir(parents=True, exist_ok=True)

    # Written aside first, so a failed write keeps the old settings.
    partial = path.with_suffix('.partial')
    partial.write_text(json.dumps(asdict(settings), indent=1) + '\n', encoding='utf-8')
    partial.replace(path)
