'''
The settings the player chooses.
'''

from dataclasses import dataclass


WINDOW_SIZES = ((960, 640), (1280, 720), (1600, 900), (1920, 1080))


@dataclass(frozen=True)
class Settings:
    '''
    window_size is one of WINDOW_SIZES. The volumes go from 0 to 1; volume
    applies to the other two.
    '''

    fullscreen: bool = False
    window_size: tuple = WINDOW_SIZES[0]
    volume: float = 1.0
    effects_volume: float = 1.0
    music_volume: float = 1.0
    music_on: bool = True

    def __post_init__(self):
        for name in ('fullscreen', 'music_on'):
            if not isinstance(getattr(self, name), bool):
                raise ValueError(f'{name} is on or off')

        for name in ('volume', 'effects_volume', 'music_volume'):
            value = getattr(self, name)

            if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1:
                raise ValueError(f'{name} goes from 0 to 1')

        if self.window_size not in WINDOW_SIZES:
            raise ValueError('window_size is not one of the sizes')

    @property
    def effects_level(self):
        '''
        How loud the effects play, from 0 to 1.
        '''
        return self.volume * self.effects_volume

    @property
    def music_level(self):
        '''
        How loud the music plays, from 0 to 1.
        '''
        return self.volume * self.music_volume * self.music_on
