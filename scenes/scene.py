'''
What the scenes share: the window, the loop, the map drawn under the
character and the menus. It is here to try the parts and is not one of
them.
'''

import os
import sys
from enum import Enum
from pathlib import Path

import pygame

from game_kit.camera import Camera
from game_kit.keyboard import read_keyboard
from game_kit.menu import Menu
from game_kit.settings_file import load_settings, save_settings, settings_path
from game_kit.settings_menu import SettingsMenu
from game_kit.sound import Sound


FPS = 60
STEP = 1 / 60
MAX_FRAME = 0.25
ZOOM = 3

EMPTY_COLOR = (44, 52, 64)
SOLID_COLOR = (98, 112, 128)
HINT_COLOR = (235, 235, 225)


class Choice(Enum):
    '''
    What the menus offer.
    '''

    PLAY = 'play'
    RESUME = 'resume'
    SETTINGS = 'settings'
    MAIN_MENU = 'main menu'
    QUIT = 'quit'


class Scene:
    '''
    It opens at its main menu; Esc pauses it. make_character gives a new
    character each time it is played from the main menu.

    effects are the sounds the character makes. step(character, elapsed,
    controls, tiles) advances it and returns the name of the effect to
    play or None. draw(surface, character, x, y) draws it at a place.
    '''

    def __init__(self, title, hint, tiles, make_character, effects, step, draw, path=None):
        self.hint = hint
        self.tiles = tiles
        self.title = title
        self.make_character = make_character
        self.character = make_character()
        self.step = step
        self.draw_character = draw

        self.path = path or settings_path('game-kit', sys.platform, os.environ, Path.home())
        self.settings, self.problems = load_settings(self.path)
        pygame.display.set_caption(title)
        self._open_window()

        self.sound = Sound(effects)

        if self.sound.problem:
            self.problems.append(self.sound.problem)

        self.font = pygame.font.Font(None, 24)
        self.clock = pygame.time.Clock()
        self.running = True
        self.pending = 0.0

        # The menus open, the one in front last; none while playing.
        self.menus = [self._main_menu()]

    def _open_window(self):
        if self.settings.fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode(self.settings.window_size)

        self.camera = Camera(self.screen.get_size(), ZOOM)
        self.view = pygame.Surface(self.camera.view_size)

    def run(self):
        '''
        Plays the scene until the player quits.
        '''
        while self.running:
            elapsed = self.clock.tick(FPS) / 1000

            for event in pygame.event.get():
                self.handle_event(event)

            self.advance(elapsed, read_keyboard(pygame.key.get_pressed()))
            self.draw()

    def handle_event(self, event):
        '''
        Takes an event of pygame to the menu in front or to the scene.
        '''
        if event.type == pygame.QUIT:
            self.running = False
        elif self.menus:
            self._handle_menu(self.menus[-1], event)
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.menus = [self._pause_menu()]

    def _handle_menu(self, menu, event):
        if isinstance(menu, SettingsMenu):
            self._handle_settings(menu, event)
            return

        choice = menu.handle_event(event)

        if choice is not None:
            self._choose(choice)

    def _main_menu(self):
        options = {'Play': Choice.PLAY, 'Settings': Choice.SETTINGS, 'Quit': Choice.QUIT}

        return Menu(self.title, options, problem=' · '.join(self.problems))

    def _pause_menu(self):
        options = {
            'Resume': Choice.RESUME,
            'Settings': Choice.SETTINGS,
            'Main menu': Choice.MAIN_MENU,
            'Quit': Choice.QUIT,
        }

        return Menu('Paused', options, back=Choice.RESUME, translucent=True)

    def _settings_menu(self):
        # As see-through as the menu it is opened from.
        translucent = self.menus[-1].rows.translucent

        return SettingsMenu(self.settings, lambda changed: save_settings(self.path, changed), translucent)

    def _choose(self, choice):
        if choice is Choice.PLAY:
            self.character = self.make_character()
            self.menus = []
        elif choice is Choice.RESUME:
            self.menus = []
        elif choice is Choice.SETTINGS:
            self.menus.append(self._settings_menu())
        elif choice is Choice.MAIN_MENU:
            self.menus = [self._main_menu()]
        elif choice is Choice.QUIT:
            self.running = False

    def _handle_settings(self, settings_menu, event):
        if settings_menu.handle_event(event):
            before, self.settings = self.settings, settings_menu.settings

            if (before.fullscreen, before.window_size) != (self.settings.fullscreen, self.settings.window_size):
                self._open_window()

        if not settings_menu.open:
            self.menus.pop()

    def advance(self, elapsed, controls):
        '''
        Advances the character by the time that passed, in whole steps. It
        waits behind the menus.
        '''
        if self.menus:
            return

        self.pending += min(elapsed, MAX_FRAME)

        while self.pending >= STEP:
            effect = self.step(self.character, STEP, controls, self.tiles)
            self.pending -= STEP

            if effect is not None:
                self.sound.play(effect, self.settings.effects_level)

    def draw(self):
        '''
        Draws the scene, the menu in front or both.
        '''
        if not self.menus or self.menus[-1].rows.translucent:
            self._draw_view()

        if self.menus:
            self.menus[-1].draw(self.screen)

        pygame.display.flip()

    def _draw_view(self):
        self.camera.follow(self.character.body.center, self.tiles.size)
        self.view.fill(EMPTY_COLOR)
        size = self.tiles.tile_size

        for row, line in enumerate(self.tiles.rows):
            for column in range(len(line)):
                if self.tiles.solid(column, row):
                    place = (column * size - self.camera.x, row * size - self.camera.y, size, size)
                    pygame.draw.rect(self.view, SOLID_COLOR, place)

        body = self.character.body
        self.draw_character(self.view, self.character, round(body.x - self.camera.x), round(body.y - self.camera.y))

        width, height = self.view.get_size()
        self.screen.blit(pygame.transform.scale(self.view, (width * ZOOM, height * ZOOM)), (0, 0))
        self.screen.blit(self.font.render(self.hint, True, HINT_COLOR), (12, 12))


def play(make_scene):
    '''
    Opens the window with the scene make_scene gives.
    '''
    pygame.init()
    make_scene().run()
    pygame.quit()
