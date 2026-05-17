import os
import pandas as pd
from gui import GridWorldWithGUI
from grids import Location, BoundedGrid
from actors import Car


class LimitedUserActionsGrid(GridWorldWithGUI):
    def __init__(self, rs: int):
        super().__init__(rs=rs)
        # prepare and set list of active cells that show the user actions
        active_cells = []
        for r in range(3):
            for c in range(3, 6):
                active_cells.append((r, c))
        self.set_active_cells_for_menu(active_cells)

class DataCollector:
    def __init__(self, f_name: str):
        self._data_collector: list = []
        output_dir = "race_results"
        if not os.path.isdir(output_dir):
            os.mkdir(output_dir)
        self._p_name: str = os.path.join(output_dir, f_name)

    def add_entry(self, time: int, row: int, col: int, car_id: str, speed: int):
        """produce entries with following info: time,row,col,car_id,speed"""
        self._data_collector.append([time, row, col, car_id, speed])

    def save(self):
        df = pd.DataFrame(self._data_collector, columns=["time", "row", "col", "car_id", "speed"])
        df.to_csv(self._p_name, index=False)


class CarRace(GridWorldWithGUI):
    def __init__(self):
        super().__init__()
        # load a 2x20 grid
        self.grid = BoundedGrid(2, 20)
        loc1 = Location(0, 0)
        car1 = Car(self.grid, loc1, Location.EAST, car_id="car_1")
        car1.put_self_in_grid(self.grid, loc1)
        loc2 = Location(1, 0)
        car2 = Car(self.grid, loc2, Location.EAST, car_id="car_2")
        car2.put_self_in_grid(self.grid, loc2)
        # load data recorder
        self._dc = DataCollector("race.csv")

    def step(self):
        """collect FCD after performing normal step"""
        super().step()
        #
        list_actors = []
        for loc in self._grid.get_occupied_locations():
            list_actors.append(self._grid.get(loc))
        for actor in list_actors:
            if isinstance(actor, Car):
                loc = actor.location
                row = loc.get_row()
                col = loc.get_col()
                self._dc.add_entry(self._step_count, row, col, actor.car_id, actor.speed)
            else:
                raise Warning(f"Actor {actor} is not a Car!")

    def _stop(self):
        super()._stop()
        self._dc.save()


if __name__ == "__main__":
    # crs = LimitedUserActionsGrid(42)
    # crs.start_gui()

    cr = CarRace()
    cr.start_gui()
