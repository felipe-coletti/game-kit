'''
Plays effects made by synth. Without a sound device the game runs silent
and problem says why.
'''

import pygame

from game_kit.synth import SAMPLE_RATE, to_bytes


class Sound:
    '''
    effects maps names to samples, as synth makes them. problem is
    empty when they can be heard.
    '''

    def __init__(self, effects):
        try:
            # pygame.init may have opened the mixer in a format of its
            # own; the sounds are made in this one.
            if pygame.mixer.get_init() not in (None, (SAMPLE_RATE, -16, 1)):
                pygame.mixer.quit()

            pygame.mixer.init(SAMPLE_RATE, -16, 1, 512)
            opened = pygame.mixer.get_init() == (SAMPLE_RATE, -16, 1)
            self.problem = '' if opened else 'no sound: the device takes another format'
        except pygame.error as error:
            self.problem = f'no sound: {error}'

        self.effects = {
            name: pygame.mixer.Sound(buffer=to_bytes(samples)) if not self.problem else None
            for name, samples in effects.items()
        }

    def play(self, name, level):
        '''
        Plays an effect at a level from 0 to 1. A name that is not among
        the effects is a KeyError, with or without a device.
        '''
        effect = self.effects[name]

        if effect is not None and level > 0:
            channel = effect.play()

            # None when every channel is busy.
            if channel is not None:
                channel.set_volume(level)
