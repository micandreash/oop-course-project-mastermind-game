"""
Original Java Code under GNU General Public License by Cay S. Horstmann (http://horstmann.com)
Translated into Python by Florian Dandl, TUM, 2023
"""
from __future__ import annotations
from color import Color, PINK, BLACK, RED, BLUE, YELLOW
from grids import Location, Grid
from abc import ABC, abstractmethod
import random
import typing as tp


class Actor(ABC):
    DEFAULT_COLOR: Color = BLACK
    MAIN_COLOR: tp.Optional[Color] = None

    def __init__(self, grid: Grid, location: Location, direction: int = Location.NORTH, color: Color = DEFAULT_COLOR):
        self._grid: Grid = grid
        self._location: Location = location
        self._direction: int = direction
        self._color: Color = color

    # ------------------------------
    # default get and setter methods
    @property
    def grid(self):
        return self._grid

    @grid.setter
    def grid(self, new_grid: Grid):
        if new_grid is not None and not isinstance(new_grid, Grid):
            raise TypeError(f"{new_grid} is no Grid instance")
        self._grid = new_grid

    @property
    def color(self):
        return self._color

    @color.setter
    def color(self, new_color: Color):
        if not isinstance(new_color, Color):
            raise TypeError(f"{new_color} is no Color instance!")
        self._color = new_color

    @property
    def direction(self):
        return self._direction

    @direction.setter
    def direction(self, new_direction: int):
        if not isinstance(new_direction, int):
            raise TypeError(f"Direction should be an integer!")
        self._direction = new_direction % Location.FULL_CIRCLE
        if self._direction < 0:
            self._direction += Location.FULL_CIRCLE

    @property
    def location(self):
        return self._location

    # ------------------
    # additional methods
    def put_self_in_grid(self, grid: Grid, loc: Location):
        """Puts this actor into the grid if it is not yet in it. If there is another actor at the given location,
        the other actor is removed.

        :param grid: the grid the actor should be added to
        :param loc: the new location in the grid
        :return: None
        """
        if self.grid is not None and grid != self.grid:
            raise AssertionError("This actor is already in a grid.")
        if loc is None:
            loc = self.location
        self.grid = grid
        possible_other_actor = self.grid.get(loc)
        if possible_other_actor is not None:
            possible_other_actor.remove_self_from_grid()
        self.grid.put(loc, self)
        self._location = loc

    def remove_self_from_grid(self):
        """Removes this actor from its grid if it is in the grid.

        :return: None
        """
        if not self.grid:
            raise AssertionError("This actor is not in the grid.")
        if self.grid.get(self.location) != self:
            raise AssertionError(f"Consistency error: The grid contains a different actor at location {self.location}")
        self.grid.remove(self.location)
        self.grid = None
        self._location = None

    def move_to(self, new_location: Location):
        """Moves this actor to a new location. If there is another actor at the given location,
        the other actor is removed.

        :param new_location:the new location in the grid
        :return: None
        """
        if self.grid is None:
            raise AssertionError("This actor is not in a grid.")
        if self.grid.get(self.location) != self:
            raise AssertionError(f"Consistency error: The grid contains a different actor at location {self.location}")
        if not self.grid.is_valid(new_location):
            raise AssertionError(f"Location {new_location} is not valid for the current grid.")

        if new_location == self.location:
            return
        # remove self from its current location
        self.grid.remove(self.location)
        # possibly remove other actor at new_location
        possible_other_actor = self.grid.get(new_location)
        if possible_other_actor is not None:
            possible_other_actor.remove_self_from_grid()
        self._location = new_location
        self.grid.put(new_location, self)

    @abstractmethod
    def act(self):
        """This method determines the actions of an actor within a step and has to be overwritten in subclasses."""
        pass

    def __str__(self):
        return f"{self.__class__.__name__} [location={self.location}, direction={self.direction}, color={self.color}]"


class Turner(Actor):
    def act(self):
        """Reverses the direction of this actor.
        :return: None
        """
        self.direction = self.direction + self.location.HALF_CIRCLE


class Rock(Actor):
    """A rock does nothing. It is commonly used to block other actors from moving."""
    DEFAULT_COLOR = BLACK

    def __init__(self, grid: Grid, location: Location, direction: int= Location.NORTH, color: Color = DEFAULT_COLOR):
        super().__init__(grid, location, direction, color)

    def act(self):
        """Does nothing"""
        pass


class Flower(Actor):
    """A flower looses 5% of its color in each time step"""
    DARKENING_FACTOR: float = 0.05
    # DARKENING_FACTOR = 0.2
    DEFAULT_COLOR: Color = PINK

    def __init__(self, grid: Grid, location: Location, direction: int = Location.NORTH, color: Color = DEFAULT_COLOR):
        super().__init__(grid, location, direction, color)

    def act(self):
        """Causes the color of this flower to darken.

        :return: None
        """
        new_red = self.color.get_red() * (1 - self.DARKENING_FACTOR)
        new_green = self.color.get_green() * (1 - self.DARKENING_FACTOR)
        new_blue = self.color.get_blue() * (1 - self.DARKENING_FACTOR)
        new_color = Color(new_red, new_green, new_blue)
        self.color = new_color


class Bug(Actor):
    DEFAULT_COLOR: Color = RED

    def __init__(self, grid: Grid, location: Location, direction: int, color: Color = DEFAULT_COLOR):
        """By default, bugs are red."""
        super().__init__(grid, location, direction, color)

    def act(self):
        """Moves if it can move, turns otherwise.

        :return: None
        """
        if self.can_move():
            self.move()
        else:
            self.turn()

    def turn(self):
        """Turns the bug 45 degrees to the right without changing its location.

        :return: None
        """
        self.direction = self.direction + Location.HALF_RIGHT

    def move(self):
        """Moves the bug forward, putting a flower into the location it previously occupied.

        :return: None
        """
        if self.grid is None:
            return
        old_loc = self.location
        next_loc = old_loc.get_adjacent_location(self.direction)
        if self.grid.is_valid(next_loc):
            self.move_to(next_loc)
        else:
            print(f"Actor {self} move() towards {next_loc} is not valid. Removing the actor.")
            self.remove_self_from_grid()
        flower = Flower(self.grid, old_loc, color=self.color)
        flower.put_self_in_grid(self.grid, old_loc)

    def can_move(self):
        """Tests whether this bug can move forward into a location that is empty or contains a flower.

        :return: bool
        """
        if self.grid is None:
            return False
        possible_next_loc = self.location.get_adjacent_location(self.direction)
        if not self.grid.is_valid(possible_next_loc):
            return False
        neighbor = self.grid.get(possible_next_loc)
        return neighbor is None or isinstance(neighbor, Flower)

class BoxBugT(Bug):
    """A BoxBug traces out a square box of a given size."""
    DEFAULT_COLOR: Color = RED

    def __init__(self, grid: Grid, loc: Location, direction: int, col: Color = DEFAULT_COLOR, length: int = 2):
        super().__init__(grid, loc, direction, col)
        self._steps: int = 0
        self._side_length: int = length

    def act(self):
        """Moves to the next location of the square.

        :return: None
        """
        if self._steps < self._side_length and self.can_move():
            self.move()
            self._steps += 1
        else:
            self.turn()
            self.turn()
            self._steps = 0


class CritterT(Actor):
    def act(self):
        """A critter acts by getting a list of other actors, processing that list,
        getting locations to move to, selecting one of them, and moving to the selected location.

        :return: None
        """
        if self.grid is None:
            return
        affected_actors = self._get_actors()
        self._process_actors(affected_actors)
        possible_move_locations = self._get_move_locations()
        new_loc = self._select_move_location(possible_move_locations)
        self.move_to(new_loc)

    def _get_actors(self) -> tp.List[Actor]:
        """Gets the actors for processing. Implemented to return the actors that
        occupy neighboring grid locations.

        :return: list of actors
        """
        return self.grid.get_neighbors(self.location)

    @staticmethod
    def _process_actors(list_actors: tp.List[Actor]):
        """Implemented to "eat" (i.e. remove) selected actors that are not
        rocks or critters.

        :param list_actors: the possibly affected actors
        :return: None
        """
        for actor in list_actors:
            if not isinstance(actor, Rock) and not isinstance(actor, CritterT):
                actor.remove_self_from_grid()

    def _get_move_locations(self) -> tp.List[Location]:
        """Gets a list of possible locations for the next move. These locations must
        be valid in the grid of this critter. Implemented to return the empty
        neighboring locations.

        :return: possible locations
        """
        return self.grid.get_empty_adjacent_locations(self.location)

    def _select_move_location(self, list_locations: tp.List[Location]) -> Location:
        """Selects the location for the next move. Implemented to randomly pick one
        of the possible locations, or to return the current location if
        list_locations has size 0.

        :param list_locations: the possible locations
        :return: the selected location
        """
        if len(list_locations) == 0:
            return self.location
        return random.choice(list_locations)


class DisposableBugT(Bug):
    """A disposable bug has an additional chance of turning and a chance to die every several steps."""
    DEFAULT_COLOR: Color = BLUE

    def __init__(self, grid: Grid, location: Location, direction: int, color: Color = DEFAULT_COLOR):
        """By default, bugs are always blue."""
        if color != self.DEFAULT_COLOR:
            color = self.DEFAULT_COLOR
        super().__init__(grid, location, direction, color=color)
        self._turn_prob: float = 0.4
        self._cycle_steps: int = 0
        self._cycle_length: int = 10
        self._die_prob: float = 0.8

    def __str__(self):
        return f"{self.__class__.__name__} [location={self.location}, direction={self.direction}, color={self.color}," \
               f" steps in cycle: {self._cycle_steps}/{self._cycle_length}]"

    def act(self):
        """A disposable bug behaves like a bug with following exceptions:
        - in every step, it has a 40% chance of an additional turn
        - every 10 steps, it has an 80% chance of dying

        :return: None
        """
        super().act()
        rd = random.random()
        if rd <= self._turn_prob:
            self.turn()
        self._cycle_steps += 1
        if self._cycle_steps == self._cycle_length:
            self._cycle_steps = 0
            rd = random.random()
            if rd <= self._die_prob:
                self.remove_self_from_grid()


class BreederT(Bug):
    """A breeder bug has a chance of creating a BabyBug instead of a flower."""
    DEFAULT_COLOR: Color = RED

    def __init__(self, grid: Grid, location: Location, direction: int, color: Color = DEFAULT_COLOR):
        """By default, bugs are always blue."""
        if color != self.DEFAULT_COLOR:
            color = self.DEFAULT_COLOR
        super().__init__(grid, location, direction, color=color)
        self._breed_prob: float = 0.15

    def move(self):
        """A breeder bug either leaves a flower (bug default behavior) or a BabyBug."""
        rd = random.random()
        if rd <= self._breed_prob:
            if self.grid is None:
                return
            old_loc = self.location
            next_loc = old_loc.get_adjacent_location(self.direction)
            if self.grid.is_valid(next_loc):
                self.move_to(next_loc)
            else:
                print(f"Actor {self} move() towards {next_loc} is not valid. Removing the actor.")
                self.remove_self_from_grid()
            baby_bug = BabyBugT(self.grid, next_loc, self.direction)
            baby_bug.put_self_in_grid(self.grid, old_loc)
        else:
            super().move()


class BabyBugT(Bug):
    """A baby bug eats flowers and can become a DisposableBug or a Breeder"""
    DEFAULT_COLOR: Color = YELLOW

    def __init__(self, grid: Grid, location: Location, direction: int, color: Color = DEFAULT_COLOR):
        """By default, bugs are always blue."""
        if color != self.DEFAULT_COLOR:
            color = self.DEFAULT_COLOR
        super().__init__(grid, location, direction, color=color)
        self._eat_counter: int = 0
        self._eat_limit: int = 3
        self._breeder_prob: float = 0.5

    def __str__(self):
        return f"{self.__class__.__name__} [location={self.location}, direction={self.direction}, color={self.color}," \
               f" flowers eaten: {self._eat_counter}/{self._eat_limit}]"

    def act(self):
        """A baby bug acts like a bug first, but it also eats a flower in front of itself. After eating three flower,
        it either becomes a DisposableBug or a Breeder"""
        next_loc = self.location.get_adjacent_location(self.direction)
        if self.grid.is_valid(next_loc):
            neighbor = self.grid.get(next_loc)
        else:
            neighbor = None
        if isinstance(neighbor, Flower):
            neighbor.remove_self_from_grid()
            self._eat_counter += 1
            if self._eat_counter == self._eat_limit:
                current_grid = self.grid
                current_location = self.location
                current_direction = self.direction
                self.remove_self_from_grid()
                rd = random.random()
                if rd <= self._breeder_prob:
                    created_actor = BreederT(current_grid, current_location, current_direction)
                else:
                    created_actor = DisposableBugT(current_grid, current_location, current_direction)
                created_actor.put_self_in_grid(current_grid, current_location)
        super().act()


class Car(Rock):
    """This models a Car in a Nagel-Schreckenberg model."""
    DEFAULT_COLOR = BLACK

    def __init__(self, grid: Grid, location: Location, direction: int = Location.NORTH, color: Color = DEFAULT_COLOR,
                 car_id: str = "Default_Car_ID", des_speed: int = 3, init_speed: int = 1):
        super().__init__(grid, location, direction, color)
        self._car_id: str = car_id
        self._des_speed: int = des_speed
        self._speed: int = init_speed
        #
        self._dawdle_prob = 0.25

    @property
    def car_id(self):
        return self._car_id

    @property
    def speed(self):
        return self._speed

    def act(self):
        if self._speed < self._des_speed:
            self._speed += 1
        self._decelarate()
        p = random.random()
        if p < self._dawdle_prob:
            self._speed = max(self._speed - 1, 0)
        self._move()

    def _decelarate(self):
        """if another actor is in the way, decelarate to use the gap"""
        start_possible_next_loc = self.location
        for i in range(self._speed):
            possible_next_loc = start_possible_next_loc.get_adjacent_location(self.direction)
            if not self.grid.is_valid(possible_next_loc):
                return
            neighbor = self.grid.get(possible_next_loc)
            if neighbor is not None:
                self._speed = i
                # print(f"Car {self._car_id} has to remove its speed to {self._speed}")
                return
            start_possible_next_loc = possible_next_loc

    def _move(self):
        """move according to current speed, and remove if end of Grid is reached"""
        start_possible_next_loc = self.location
        for i in range(self._speed):
            possible_next_loc = start_possible_next_loc.get_adjacent_location(self.direction)
            if not self.grid.is_valid(possible_next_loc):
                self.remove_self_from_grid()
                return
            self.move_to(possible_next_loc)
            start_possible_next_loc = possible_next_loc

def get_all_default_actors():
    return [Turner, Bug, Flower, Rock]
