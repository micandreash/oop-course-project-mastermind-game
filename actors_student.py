from __future__ import annotations
from actors import Actor
from grids import Location, Grid
from color import Color, RED, BLUE, YELLOW, PINK, GRAY, ORANGE, WHITE, BLACK
import random
import typing as tp

class PlayPeg(Actor):

    PLAYING_COLORS: tp.List[Color] = [RED, BLUE, YELLOW, PINK, GRAY, ORANGE]

    def __init__(self, grid: Grid,
                 location: Location,
                 direction: int = Location.NORTH,
                 color: Color = None):

        if color is None:
            color = random.choice(self.PLAYING_COLORS)

        super().__init__(grid, location, direction, color)

    def act(self):
        self.color = random.choice(self.PLAYING_COLORS)

class SecretPeg(PlayPeg):

    DEFAULT_COLOR = WHITE

    def __init__(self, grid: Grid,
                 location: Location,
                 direction: int = Location.NORTH):

        super().__init__(grid, location, direction,
                         color=self.DEFAULT_COLOR)

        self._secret_color = random.choice(self.PLAYING_COLORS)

    @property
    def secret_color(self):
        return self._secret_color

    def __str__(self):
        return "SecretPeg"

class NormalPeg(PlayPeg):

    def __str__(self):
        return "NormalPeg"

class WhitePeg(Actor):

    DEFAULT_COLOR = WHITE

    def __init__(self, grid: Grid,
                 location: Location,
                 direction: int= Location.NORTH):
        super().__init__(grid, location, direction)

    def act(self):
        pass

    def __str__(self):
        return "WhitePeg"

class BlackPeg(Actor):

    DEFAULT_COLOR = BLACK

    def __init__(self, grid: Grid,
                 location: Location,
                 direction: int= Location.NORTH):

        super().__init__(grid, location, direction)

    def act(self):
        pass

    def __str__(self):
        return "BlackPeg"

def get_all_added_actors():
    return [SecretPeg, NormalPeg, WhitePeg, BlackPeg]