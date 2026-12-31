'''
Menus: white text, centered, on a dark background or on a translucent
one that lets the paused game show. They work with the arrows and Enter
or with the mouse.
'''

import pygame


BACKGROUND_COLOR = (18, 20, 24)
TEXT_COLOR = (255, 255, 255)
HINT_COLOR = (170, 174, 182)
PROBLEM_COLOR = (255, 130, 130)
SELECTED_COLOR = (62, 68, 80)
DISABLED_COLOR = (110, 114, 122)

# How much of the background covers the game under a translucent menu,
# from 0 to 255.
TRANSLUCENT_ALPHA = 190

TITLE_HEIGHT = 90

# From the middle of the title to the first row.
TITLE_GAP = 60

ROW_WIDTH = 600
ROW_HEIGHT = 34


class Rows:
    '''
    The rows of any menu: which one is selected and how they are drawn.
    Menu and SettingsMenu say what the rows are.
    '''

    def __init__(self, title, count, translucent):
        self.title = title
        self.count = count
        self.translucent = translucent
        self.selected = 0

        # Where the rows were last drawn, for the mouse.
        self.areas = []

        self.title_font = pygame.font.Font(None, 56)
        self.font = pygame.font.Font(None, 30)
        self.small_font = pygame.font.Font(None, 22)

    def handle_event(self, event):
        '''
        Moves the selection. Returns whether the selected row was chosen,
        with Enter or a click.
        '''
        if event.type == pygame.MOUSEMOTION:
            self._select_at(event.pos)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self._select_at(event.pos)

        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_DOWN):
                self.selected = (self.selected + (1 if event.key == pygame.K_DOWN else -1)) % self.count

            return event.key in (pygame.K_RETURN, pygame.K_KP_ENTER)

        return False

    def _select_at(self, position):
        '''
        Selects the row at a position; returns whether there is one.
        '''
        for index, area in enumerate(self.areas):
            if area.collidepoint(position):
                self.selected = index
                return True

        return False

    def draw(self, screen, rows, hint='', problem=''):
        '''
        rows are (label, enabled) pairs. A translucent menu is drawn over
        what the screen already shows.
        '''
        self._draw_background(screen)
        self._place(*screen.get_size())
        self._draw_rows(screen, rows)

        center, bottom = screen.get_width() // 2, screen.get_height()
        self._text(screen, self.title_font, self.title, TEXT_COLOR, (center, self.areas[0].top - TITLE_GAP))
        self._text(screen, self.small_font, problem, PROBLEM_COLOR, (center, bottom - 70))
        self._text(screen, self.small_font, hint, HINT_COLOR, (center, bottom - 40))

    def _draw_background(self, screen):
        if not self.translucent:
            screen.fill(BACKGROUND_COLOR)
            return

        shade = pygame.Surface(screen.get_size())
        shade.fill(BACKGROUND_COLOR)
        shade.set_alpha(TRANSLUCENT_ALPHA)
        screen.blit(shade, (0, 0))

    def _place(self, width, height):
        '''
        Centers the rows, with the title above them.
        '''
        left = (width - ROW_WIDTH) // 2
        top = (height + TITLE_HEIGHT - ROW_HEIGHT * self.count) // 2
        self.areas = [pygame.Rect(left, top + index * ROW_HEIGHT, ROW_WIDTH, ROW_HEIGHT) for index in range(self.count)]

    def _draw_rows(self, screen, rows):
        for index, ((label, enabled), area) in enumerate(zip(rows, self.areas, strict=True)):
            if index == self.selected:
                pygame.draw.rect(screen, SELECTED_COLOR, area)

            self._text(screen, self.font, label, TEXT_COLOR if enabled else DISABLED_COLOR, area.center)

    @staticmethod
    def _text(screen, font, text, color, center):
        if text:
            surface = font.render(text, True, color)
            screen.blit(surface, surface.get_rect(center=center))


class Menu:
    '''
    options maps each label to the value handle_event returns when it is
    chosen. Esc returns the value of back, if there is one. problem is a
    problem to show under the options.
    '''

    def __init__(self, title, options, back=None, translucent=False, problem=''):
        if not options:
            raise ValueError('a menu needs an option')

        self.options = tuple(options.items())
        self.back = back
        self.problem = problem
        self.rows = Rows(title, len(self.options), translucent)

    def handle_event(self, event):
        '''
        Returns the value chosen or None.
        '''
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return self.back

        if self.rows.handle_event(event):
            return self.options[self.rows.selected][1]

        return None

    def draw(self, screen):
        '''
        Draws the menu over the whole screen.
        '''
        self.rows.draw(screen, [(label, True) for label, _ in self.options], problem=self.problem)
