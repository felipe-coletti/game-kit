'''
Sounds made in code, like old games: square, triangle and sine waves
and noise with a short attack and release. They are lists of samples
from -1 to 1 at SAMPLE_RATE samples per second, mono.
'''

import math
import random
from array import array
from enum import Enum


SAMPLE_RATE = 22050


class Wave(Enum):
    '''
    The shape of a tone.
    '''

    SQUARE = 'square'
    TRIANGLE = 'triangle'
    SINE = 'sine'


def note_frequency(midi):
    '''
    The frequency, in hertz, of a note by its MIDI number: 69 is the A of
    440.
    '''
    return 440.0 * 2 ** ((midi - 69) / 12)


def _count(seconds):
    '''
    How many samples a sound of that length has.
    '''
    if seconds <= 0:
        raise ValueError('a sound lasts more than 0 seconds')

    return max(1, int(seconds * SAMPLE_RATE))


def _level(index, count, volume, attack, release, decay):
    '''
    How loud a sample is.
    '''
    return volume * _envelope(index, count, attack, release) * math.exp(-decay * index / SAMPLE_RATE)


def _envelope(index, count, attack, release):
    '''
    How loud, from 0 to 1, a sample is within the attack and the release.
    '''
    attack_count = max(1, int(attack * SAMPLE_RATE))
    release_count = max(1, int(release * SAMPLE_RATE))

    if index < attack_count:
        return index / attack_count

    if index > count - release_count:
        return max(0.0, (count - index) / release_count)

    return 1.0


def tone(frequency, seconds, wave=Wave.SQUARE, volume=0.5, attack=0.005, release=0.05, duty=0.5, slide=1.0, decay=0.0):
    '''
    A tone. slide changes the frequency by that many times over the tone
    (2 ends an octave up, 0.5 an octave down); decay fades it out
    exponentially, by that much per second. duty is how much of a square
    wave is up, from 0 to 1.
    '''
    if min(frequency, slide) <= 0:
        raise ValueError('a frequency and its slide are above 0')

    count = _count(seconds)
    samples = []
    phase = 0.0

    for index in range(count):
        progress = index / count
        current = frequency * slide**progress
        phase = (phase + current / SAMPLE_RATE) % 1.0

        if wave is Wave.SQUARE:
            value = 1.0 if phase < duty else -1.0
        elif wave is Wave.TRIANGLE:
            value = 4 * abs(phase - 0.5) - 1
        else:
            value = math.sin(2 * math.pi * phase)

        level = _level(index, count, volume, attack, release, decay)
        samples.append(value * level)

    return samples


def noise(seconds, volume=0.5, attack=0.002, release=0.05, smooth=0.0, decay=0.0, seed=0):
    '''
    White noise; smooth, from 0 to below 1, softens it toward a rumble.
    Its own draws, from the seed, never the world's.
    '''
    if not 0 <= smooth < 1:
        raise ValueError('smooth goes from 0 to below 1')

    generator = random.Random(seed)
    count = _count(seconds)
    samples = []
    last = 0.0

    for index in range(count):
        last = last * smooth + generator.uniform(-1, 1) * (1 - smooth)
        level = _level(index, count, volume, attack, release, decay)
        samples.append(last * level)

    # Smoothing makes it quieter: bring it back up.
    gain = 1 / max(0.05, (1 - smooth) ** 0.5)

    return [sample * gain for sample in samples]


def mix(*parts):
    '''
    Plays the parts together, each a (start in seconds, samples) pair or
    just samples starting at 0.
    '''
    placed = [(0.0, part) if isinstance(part, list) else part for part in parts]
    length = max(int(start * SAMPLE_RATE) + len(samples) for start, samples in placed)
    mixed = [0.0] * length

    for start, samples in placed:
        offset = int(start * SAMPLE_RATE)

        for index, value in enumerate(samples):
            mixed[offset + index] += value

    return mixed


def to_bytes(samples):
    '''
    16-bit signed samples, clipped.
    '''
    return array('h', (int(max(-1.0, min(1.0, sample)) * 32767) for sample in samples)).tobytes()
