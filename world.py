"""
Original Java Code under GNU General Public License by Alyce Brady, Chris Nevison, APCS Development Committee,
Cay S. Horstmann (http://www.collegeboard.com)
Translated into Python by Florian Dandl, TUM, 2023
"""
from __future__ import annotations
import typing as tp
import random
from actors import get_all_default_actors
from actors_student import get_all_added_actors
from grids import BoundedGrid, Location

if tp.TYPE_CHECKING:
    from actors import Actor
    from grids import Grid


class GridWorld:
    DEFAULT_ROWS = 10
    DEFAULT_COLS = 10

    def __init__(self, grid: Grid = None, rs=42):
        if grid:
            self._grid: Grid = grid
        else:
            self._grid: Grid = BoundedGrid(self.DEFAULT_ROWS, self.DEFAULT_COLS)
        self._occupant_class_names: list = []
        self._add_default_actors()
        self._add_new_actors()
        self.grid_class_names: set = {"BoundedGrid", "UnboundedGrid"}
        random.seed(rs)
        # new for MarathonGame
        self._step_count = 0

    @property
    def grid(self) -> Grid:
        return self._grid

    @grid.setter
    def grid(self, new_grid: Grid):
        if new_grid != self._grid:
            self._grid = new_grid

    def __str__(self):
        r_min = 0
        r_max = self._grid.get_num_rows()
        c_min = 0
        c_max = self._grid.get_num_cols()
        # consider unbound case
        if r_max < 0 or c_max < 0:
            for loc in self._grid.get_occupied_locations():
                r, c = loc.get_row(), loc.get_col()
                if r < r_min:
                    r_min = r
                elif r > r_max:
                    r_max = r
                if c < c_min:
                    c_min = c
                elif c > c_max:
                    c_max = c
        # build string (possibly limit length per field)
        s = ""
        for i in range(r_min, r_max):
            for j in range(c_min, c_max):
                poss_actor = self._grid.get(Location(i,j))
                if poss_actor is None:
                    s += " "
                else:
                    s += str(poss_actor)[:1]
            if i != r_max - 1:
                s += "\n"
        return s

    def _add_default_actors(self):
        for actor in get_all_default_actors():
            self._add_occupant_class(actor)

    def _add_new_actors(self):
        for actor in get_all_added_actors():
            self._add_occupant_class(actor)

    def _get_occupant_classes(self) -> list:
        return self._occupant_class_names

    def _add_occupant_class(self, class_name: str):
        self._occupant_class_names.append(class_name)

    def _get_random_empty_location(self) -> Location:
        """Randomly returns a valid location in the grid."""
        n_rows = self._grid.get_num_rows()
        n_cols = self._grid.get_num_cols()
        if n_rows > 0 and n_cols > 0:
            # bounded grid
            list_empty_loc = []
            for i in range(n_rows):
                for j in range(n_cols):
                    loc = Location(i, j)
                    if self._grid.is_valid(loc) and self._grid.get(loc) is None:
                        list_empty_loc.append(loc)
            return random.choice(list_empty_loc)
        else:
            # unbounded grid: create random locations within DEFAULT range until empty slot is found
            counter = 0
            max_r = self.DEFAULT_ROWS
            max_c = self.DEFAULT_COLS
            while True:
                if counter > max_r * max_c:
                    max_r = max_r * self.DEFAULT_ROWS
                    max_c = max_c * self.DEFAULT_COLS
                if n_rows < 0:
                    r = random.randint(0, max_r)
                else:
                    r = random.randint(0, n_rows)
                if n_cols < 0:
                    c = random.randint(0, max_c)
                else:
                    c = random.randint(0, n_cols)
                loc = Location(r,c)
                if self._grid.is_valid(loc) and self._grid.get(loc) is None:
                    return loc

    def add(self, actor: Actor, loc: Location = None):
        """Adds an actor to this world at a given location. If no location is given, a random free location is chosen"""
        if loc is None:
            loc = self._get_random_empty_location()
        if loc is not None:
            actor.put_self_in_grid(self._grid, loc)

    def remove(self, loc: Location) -> tp.Optional[Actor]:
        """Removes an actor from a specific location if there was one and returns this actor."""
        p_actor = self._grid.remove(loc)
        return p_actor

    def step(self):
        """Performs actions sequentially for all actors in occupied locations.
        BEWARE: actors that are removed due to actions of other actors do not perform actions.
        """
        list_actors = []
        for loc in self._grid.get_occupied_locations():
            list_actors.append(self._grid.get(loc))
        for actor in list_actors:
            # only act if another actor has not removed this actor
            if actor.grid == self._grid:
                actor.act()
        self._step_count += 1
