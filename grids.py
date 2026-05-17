"""
Original Java Code under GNU General Public License by Alyce Brady, Chris Nevison, APCS Development Committee,
Cay S. Horstmann (http://www.collegeboard.com)
Translated into Python by Florian Dandl, TUM, 2023
"""
from __future__ import annotations
from abc import ABC, abstractmethod
import typing as tp
import math
import numpy as np

# check whether this works or leads to a cyclic import statement -> replace Actor with Object in this case
if tp.TYPE_CHECKING:
    from actors import Actor


class Location:
    """A Location object represents the row and column of a location in a two-dimensional grid."""
    # turn angles
    LEFT = -90
    RIGHT = 90
    HALF_LEFT = -45
    HALF_RIGHT = 45
    FULL_CIRCLE = 360
    HALF_CIRCLE = 180
    AHEAD = 0
    # compass directions
    NORTH = 0
    NORTHEAST = 45
    EAST = 90
    SOUTHEAST = 135
    SOUTH = 180
    SOUTHWEST = 225
    WEST = 270
    NORTHWEST = 315

    def __init__(self, row: int, col: int):
        self.row: int = row
        self.col: int = col

    def get_row(self):
        return self.row

    def get_col(self):
        return self.col

    def __eq__(self, other: Location) -> bool:
        return self.get_row() == other.get_row() and self.get_col() == other.get_col()

    def __str__(self):
        return f"({self.row},{self.col})"

    def __hash__(self):
        return self.row*1000 + self.col

    def get_adjacent_location(self, direction: int) -> Location:
        """Gets the adjacent location in any one of the eight compass directions.

        :param direction: the direction in which to find a neighbor location
        :return: the adjacent location in the direction that is closest to direction
        """
        # adjust direction to be multiple of 45 degrees; move to interval [0,360]
        adjusted_direction = (direction + self.HALF_RIGHT / 2) % self.FULL_CIRCLE
        if adjusted_direction < 0:
            adjusted_direction += self.HALF_CIRCLE
        adjusted_direction = (adjusted_direction // self.HALF_RIGHT) * self.HALF_RIGHT
        # get delta column/row
        dc = 0
        dr = 0
        if adjusted_direction == self.EAST:
            dc = 1
        elif adjusted_direction == self.SOUTHEAST:
            dc = 1
            dr = 1
        elif adjusted_direction == self.SOUTH:
            dr = 1
        elif adjusted_direction == self.SOUTHWEST:
            dc = -1
            dr = 1
        elif adjusted_direction == self.WEST:
            dc = -1
        elif adjusted_direction == self.NORTHWEST:
            dc = -1
            dr = -1
        elif adjusted_direction == self.NORTH:
            dr = -1
        elif adjusted_direction == self.NORTHEAST:
            dc = 1
            dr = -1
        return Location(self.get_row() + dr, self.get_col() + dc)

    def get_direction_toward(self, target: Location) -> int:
        """Returns the direction from this location toward another location.
        BEWARE: The direction is rounded to the nearest compass direction.

        :param target: location that is different from self
        :return: compass direction
        """
        dx = target.get_col() - self.get_col()
        dy = target.get_row() - self.get_row()
        # y-axis points are opposite to mathematical orientation!
        angle = math.atan2(-dy, dx) * 180 / math.pi
        # compass angle is clockwise fom y-axis
        compass_angle = self.RIGHT - angle
        # adjust direction to be multiple of 45 degrees; move to interval [0,360]
        compass_angle += self.HALF_RIGHT / 2
        if compass_angle < 0:
            compass_angle += self.FULL_CIRCLE
        return int((compass_angle // self.HALF_RIGHT) * self.HALF_RIGHT)

    def hash_code(self) -> int:
        return self.get_row() * 3737 + self.get_col()

    def compare_to(self, other: Location) -> int:
        """Compares this location to other location for ordering. Returns a negative integer, zero, or a positive
        integer as this location is less than, equal to, or greater than other.
        Locations are ordered in row-major order.

        :return: zero if the two locations are equal, or a positive integer if this location is greater than other
        """
        if self.row < other.row:
            return -1
        elif self.row > other.row:
            return 1
        if self.col < other.col:
            return -1
        elif self.col > other.col:
            return 1
        return 0


class Grid(ABC):
    """Grid provides an interface for a two-dimensional, grid-like environment containing arbitrary objects."""
    @abstractmethod
    def get_num_rows(self) -> int:
        """Returns the number of rows in this grid or -1 if grid is unbounded."""
        pass

    @abstractmethod
    def get_num_cols(self) -> int:
        """Returns the number of columns in this grid or -1 if grid is unbounded."""
        pass

    @abstractmethod
    def is_valid(self, loc: Location) -> bool:
        """Checks whether a location is valid in this grid."""
        pass

    @abstractmethod
    def put(self, loc: Location, actor: Actor) -> Actor:
        """Puts an object at a given location in this grid.

        :param loc: location in the grid
        :param actor: the actor to be put in the grid
        :return: the object that was previously at the location or None (if location was not occupied)
        """
        pass

    @abstractmethod
    def remove(self, loc: Location) -> Actor:
        """Removes the object at a given location from this grid.

        :param loc: location in the grid
        :return: the object that was removed or None (if location was not occupied)
        """
        pass

    @abstractmethod
    def get(self, loc: Location) -> Actor:
        """Returns the object at a given location in this grid or None (if location was not occupied)."""
        pass

    @abstractmethod
    def get_occupied_locations(self) -> tp.List[Location]:
        """Gets the locations in this grid that contain objects."""
        pass

    @abstractmethod
    def get_valid_adjacent_locations(self, loc: Location) -> tp.List[Location]:
        """Gets the valid locations adjacent to a given location in all eight compass directions
        (north, northeast, east, southeast, south, southwest, west, and northwest).
        The return list will have less than 8 entries if loc is at the boundary of the grid.

        :param loc: a location in this grid
        :return: a list of the valid locations adjacent to loc in this grid
        """
        pass

    @abstractmethod
    def get_empty_adjacent_locations(self, loc: Location) -> tp.List[Location]:
        """Gets the empty valid locations adjacent to a given location in all eight compass directions
        (north, northeast, east, southeast, south, southwest, west, and northwest).

        :param loc: a location in this grid
        :return: a list of the empty valid locations adjacent to loc in this grid
        """
        pass

    @abstractmethod
    def get_occupied_adjacent_locations(self, loc: Location) -> tp.List[Location]:
        """Gets the occupied valid locations adjacent to a given location in all eight compass directions
        (north, northeast, east, southeast, south, southwest, west, and northwest).

        :param loc: a location in this grid
        :return: a list of the occupied valid locations adjacent to loc in this grid
        """
        pass

    @abstractmethod
    def get_neighbors(self, loc: Location) -> tp.List[Actor]:
        """ Gets the neighboring occupants in all eight compass directions (north, northeast, east, southeast,
        south, southwest, west, and northwest).

        :param loc: a location in this grid
        :return: returns a list of the objects in the occupied locations adjacent to loc
        """
        pass


class AbstractGrid(Grid, ABC):
    """AbstractGrid contains the methods that are common to grid implementations."""
    def __str__(self):
        sl = []
        for loc in self.get_occupied_locations():
            sl.append(f"{loc}: {self.get(loc)}")
        s = ",".join(sl)
        return "{" + s + "}"

    def get_neighbors(self, loc: Location) -> list[Actor]:
        neighbors = []
        for neighbor_loc in self.get_occupied_adjacent_locations(loc):
            neighbors.append(self.get(neighbor_loc))
        return neighbors

    def get_valid_adjacent_locations(self, loc: Location) -> list[Location]:
        list_n_loc = []
        d = loc.NORTH
        for i in range(loc.FULL_CIRCLE // loc.HALF_RIGHT):
            neighbor_loc = loc.get_adjacent_location(d)
            if self.is_valid(neighbor_loc):
                list_n_loc.append(neighbor_loc)
            d += loc.HALF_RIGHT
        return list_n_loc

    def get_empty_adjacent_locations(self, loc: Location) -> list[Location]:
        list_e_n_loc = []
        for n_loc in self.get_valid_adjacent_locations(loc):
            if self.get(n_loc) is None:
                list_e_n_loc.append(n_loc)
        return list_e_n_loc

    def get_occupied_adjacent_locations(self, loc: Location) -> list[Location]:
        list_o_n_loc = []
        for n_loc in self.get_valid_adjacent_locations(loc):
            if self.get(n_loc) is not None:
                list_o_n_loc.append(n_loc)
        return list_o_n_loc


class BoundedGrid(AbstractGrid):
    """A BoundedGrid is a rectangular grid with a finite number of rows and columns."""
    def __init__(self, rows: int, cols: int):
        if rows <= 0 or cols <= 0:
            raise IOError("Bounded grid requires at least 1 row and 1 column.")
        self._occupant_list: np.array = np.array([[None] * cols]*rows)
        self._nr_rows: int = rows
        self._nr_cols: int = cols

    def get_num_rows(self) -> int:
        return self._nr_rows

    def get_num_cols(self) -> int:
        return self._nr_cols

    def is_valid(self, loc: Location) -> bool:
        return 0 <= loc.get_row() < self.get_num_rows() and 0 <= loc.get_col() < self.get_num_cols()

    def get(self, loc: Location) -> tp.Optional[Actor]:
        if not self.is_valid(loc):
            raise AssertionError(f"Location {loc} is not valid.")
        return self._occupant_list[loc.get_row(), loc.get_col()]

    def put(self, loc: Location, actor: Actor) -> tp.Optional[Actor]:
        if not self.is_valid(loc):
            raise AssertionError(f"Location {loc} is not valid.")
        old_occ = self.get(loc)
        self._occupant_list[loc.get_row(), loc.get_col()] = actor
        return old_occ

    def remove(self, loc: Location) -> tp.Optional[Actor]:
        if not self.is_valid(loc):
            raise AssertionError(f"Location {loc} is not valid.")
        old_occ = self.get(loc)
        self._occupant_list[loc.get_row(), loc.get_col()] = None
        return old_occ

    def get_occupied_locations(self) -> list[Location]:
        occ_locs = []
        for r in range(self._nr_rows):
            for c in range(self._nr_cols):
                loc = Location(r, c)
                if self.get(loc) is not None:
                    occ_locs.append(loc)
        return occ_locs


class UnboundedGrid(AbstractGrid):
    """An UnboundedGrid is a rectangular grid with an unbounded number of rows and columns."""
    def __init__(self):
        self._occ_dict: dict = {}

    def get_num_rows(self) -> int:
        return -1

    def get_num_cols(self) -> int:
        return -1

    def is_valid(self, loc: Location) -> bool:
        return True

    def get(self, loc: Location) -> tp.Optional[Actor]:
        return self._occ_dict.get(loc)

    def put(self, loc: Location, actor: Actor) -> tp.Optional[Actor]:
        old_occ = self._occ_dict.get(loc)
        self._occ_dict[loc] = actor
        return old_occ

    def remove(self, loc: Location) -> tp.Optional[Actor]:
        old_occ = self._occ_dict.get(loc)
        self._occ_dict[loc] = None
        return old_occ

    def get_occupied_locations(self) -> list[Location]:
        return list(self._occ_dict.keys())


def add_angles(angle_1: int, angle_2: int) -> int:
    """This method adds two angles and returns an angle between 0 and 360 degrees."""
    if type(angle_1) != int or type(angle_2) != int:
        raise TypeError("Angles have to be integers in GridWorld.")
    ang = angle_1 + angle_2
    if ang < 0:
        return ang + Location.FULL_CIRCLE
    if ang > Location.FULL_CIRCLE:
        return ang - Location.FULL_CIRCLE
    return ang