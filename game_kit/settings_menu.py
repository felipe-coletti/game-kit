'''
A menu where the player changes the settings, with the arrows or the
mouse. Each change is kept at once.
'''

from collections.abc import Callable
from dataclasses import dataclass, replace

import pygame

from game_kit.menu import Rows
from game_kit.settings import WINDOW_SIZES, Settings


# Volumes change by this, with the arrows or a click.
VOLUME_STEP = 0.1


@dataclass(frozen=True)
class SettingRow:
    '''
    A setting in the menu. shown gives its value as text. changed gives
    the settings one step up or down, where wrap goes back to the start
    past the end. enabled says whether it applies.
    '''

    label: str
    shown: Callable[[Settings], str]
    changed: Callable[[Settings, int, bool], Settings]
    enabled: Callable[[Settings], bool] = lambda settings: True


def _next_size(size, step):
    return WINDOW_SIZES[(WINDOW_SIZES.index(size) + step) % len(WINDOW_SIZES)]


def _next_volume(volume, step, wrap):
    if wrap and volume >= 1.0:
        return 0.0

    return min(1.0, max(0.0, round(volume + step * VOLUME_STEP, 2)))


def _percentage(volume):
    return f'{round(volume * 100)}%'


SETTING_ROWS = (
    SettingRow(
        'Screen',
        lambda settings: 'Fullscreen' if settings.fullscreen else 'Window',
        lambda settings, step, wrap: replace(settings, fullscreen=not settings.fullscreen),
    ),
    SettingRow(
        'Window size',
        lambda settings: '{} × {}'.format(*settings.window_size),
        lambda settings, step, wrap: replace(settings, window_size=_next_size(settings.window_size, step)),
        enabled=lambda settings: not settings.fullscreen,
    ),
    SettingRow(
        'Volume',
        lambda settings: _percentage(settings.volume),
        lambda settings, step, wrap: replace(settings, volume=_next_volume(settings.volume, step, wrap)),
    ),
    SettingRow(
        'Effects',
        lambda settings: _percentage(settings.effects_volume),
        lambda settings, step, wrap: replace(
            settings, effects_volume=_next_volume(settings.effects_volume, step, wrap)
        ),
    ),
    SettingRow(
        'Music',
        lambda settings: 'On' if settings.music_on else 'Off',
        lambda settings, step, wrap: replace(settings, music_on=not settings.music_on),
    ),
    SettingRow(
        'Music volume',
        lambda settings: _percentage(settings.music_volume),
        lambda settings, step, wrap: replace(settings, music_volume=_next_volume(settings.music_volume, step, wrap)),
        enabled=lambda settings: settings.music_on,
    ),
)


class SettingsMenu:
    '''
    save takes the changed settings and raises OSError when they can't be
    kept; the change is then undone and the menu says so. The menu is
    done when open turns False; settings holds the current ones.
    '''

    def __init__(self, settings, save, translucent=False):
        self.settings = settings
        self.save = save
        self.open = True
        self.problem = ''
        self.rows = Rows('Settings', len(SETTING_ROWS), translucent)

    def handle_event(self, event):
        '''
        Returns whether a setting changed, for the game to apply it.
        '''
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.open = False
                return False

            if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                return self._change(1 if event.key == pygame.K_RIGHT else -1)

        return self.rows.handle_event(event) and self._change(1, wrap=True)

    def _change(self, step, wrap=False):
        '''
        Changes the selected setting; returns whether it did.
        '''
        row = SETTING_ROWS[self.rows.selected]

        if not row.enabled(self.settings):
            return False

        changed = row.changed(self.settings, step, wrap)

        return changed != self.settings and self._keep(changed)

    def _keep(self, changed):
        '''
        Saves the settings; returns whether they were saved.
        '''
        try:
            self.save(changed)
        except OSError as error:
            self.problem = f'not saved: {error.strerror or error}'
            return False

        self.settings = changed
        self.problem = ''

        return True

    def draw(self, screen):
        '''
        Draws the settings over the whole screen.
        '''
        self.rows.draw(
            screen,
            [(f'{row.label}:  < {row.shown(self.settings)} >', row.enabled(self.settings)) for row in SETTING_ROWS],
            hint='click or left and right arrows change · kept at once · Esc back',
            problem=self.problem,
        )
