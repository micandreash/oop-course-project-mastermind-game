from gui import GridWorldWithGUI
from grids import Location, BoundedGrid
from actors_student import SecretPeg, NormalPeg, WhitePeg, BlackPeg
from color import Color, RED, BLUE, YELLOW, PINK, GRAY, ORANGE, WHITE, BLACK
import csv
import os
import tkinter as tk
import random

class PlayersRecord:

    def __init__(self, filename = "PlayersRecord.csv"):
        self._filename = filename
        self._fieldnames = ["Name", "Total Attempts"]

    def add_score(self, player_name, attempts):
        file_exists = os.path.exists(self._filename)

        with open(self._filename, 'a+', newline='') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=self._fieldnames)

            if not file_exists:
                writer.writeheader()

            writer.writerow({
                self._fieldnames[0]: player_name,
                self._fieldnames[1]: attempts})

        print(f"{player_name}'s performance saved to {self._filename}.")

    @staticmethod
    def find_next_filename(base_name="PlayersRecord"):

        counter = 1

        while True:
            filename = f"{base_name}{counter}.csv"

            if not os.path.exists(filename):
                return filename

            counter += 1

    @staticmethod
    def find_latest_filename(base_name="PlayersRecord"):

        latest_num = 0
        counter = 1

        while True:
            filename = f"{base_name}{counter}.csv"

            if os.path.exists(filename):
                latest_num = counter
            else :
                break

            counter += 1

        if latest_num > 0 :
            return f"{base_name}{latest_num}.csv"
        else :
            return f"{base_name}.csv"

class Mastermind(GridWorldWithGUI):

    ROWS = 11
    COLS = 9
    GUESS_COLS = [0, 1, 2, 3]
    SEP_COL = 4
    FEEDBACK_COLS = [5, 6, 7, 8]
    MAX_TRIES = ROWS - 1

    def __init__(self, player_name: str, records: PlayersRecord, rs=None):
        super().__init__(rs=rs)
        self.player_name = player_name
        self.records = records
        self.game_over = False
        self.grid = BoundedGrid(self.ROWS, self.COLS)
        self.active_row = 1
        self._update_active_cells()
        self.secret_pegs = []

        for col in self.GUESS_COLS:
            loc = Location(0, col)
            peg = SecretPeg(self.grid, loc)
            self.add(peg, loc)
            self.secret_pegs.append(peg)

    def _get_occupant_classes(self) -> list:
        return [NormalPeg]

    def _update_active_cells(self):

        active_cells = []

        if self.active_row <= self.MAX_TRIES:
            for col in self.GUESS_COLS:
                active_cells.append((self.active_row, col))
        self.set_active_cells_for_menu(active_cells)

    def _place_peg(self, loc, color):

        if color is None:
            valid_colors = [RED, BLUE, YELLOW, PINK, GRAY, ORANGE]
            color = random.choice(valid_colors)

        existing_peg = self.grid.get(loc)
        if isinstance(existing_peg, NormalPeg):
            existing_peg.color = color
        else:
            self.add(NormalPeg(self.grid, loc, color=color), loc)

        self.repaint()

    def _create_context_menu(self, event):
        if self.game_over:
            return

        loc = self.selected_location
        if loc is None or not self.grid.is_valid(loc):
            return

        active_cells = self._GridWorldWithGUI__active_cells_for_menu
        if active_cells is not None and (loc.get_row(), loc.get_col()) not in active_cells:
            return

        menu = tk.Menu(self.mf, tearoff=0)

        existing_peg = self.grid.get(loc)
        if existing_peg:
            menu.add_command(label="act", command=self.single_act)

            color_submenu = tk.Menu(menu, tearoff=0)
            valid_colors = [
                ("RED", RED), ("BLUE", BLUE), ("YELLOW", YELLOW),
                ("PINK", PINK), ("GRAY", GRAY), ("ORANGE", ORANGE)
            ]

            for name, color_obj in valid_colors:
                color_submenu.add_command(
                    label=name,
                    command=lambda c=color_obj: self._place_peg(loc, c)
                )

            menu.add_cascade(label="NormalPeg(color)", menu=color_submenu)

        else:
            menu.add_command(
                label="NormalPeg()",
                command=lambda: self._place_peg(loc, None)
            )

            color_submenu = tk.Menu(menu, tearoff=0)
            valid_colors = [
                ("RED", RED), ("BLUE", BLUE), ("YELLOW", YELLOW),
                ("PINK", PINK), ("GRAY", GRAY), ("ORANGE", ORANGE)
            ]

            for name, color_obj in valid_colors:
                color_submenu.add_command(
                    label=name,
                    command=lambda c=color_obj: self._place_peg(loc, c)
                )

            menu.add_cascade(label="NormalPeg(color)", menu=color_submenu)

        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def step(self):
        if self.game_over:
            return

        secret_pegs_loc = {}
        normal_pegs_loc = {}

        for col in self.GUESS_COLS:
            loc = Location(0, col)
            peg = self.grid.get(loc)
            if isinstance(peg, SecretPeg):
                secret_pegs_loc[loc] = peg

        for col in self.GUESS_COLS:
            loc = Location(self.active_row, col)
            peg = self.grid.get(loc)
            if isinstance(peg, NormalPeg):
                normal_pegs_loc[loc] = peg

        if len(normal_pegs_loc) < len(self.GUESS_COLS):
            self.set_message("Please fill all your four guesses before continuing.")
            return

        black_pegs = 0
        white_pegs = 0

        secret_colors = [peg.secret_color for peg in secret_pegs_loc.values()]
        guess_colors = [peg.color for peg in normal_pegs_loc.values()]

        secret_temp = list(secret_colors)
        guess_temp = list(guess_colors)

        i = len(secret_temp) - 1
        while i >= 0:
            if secret_temp[i] == guess_temp[i]:
                black_pegs += 1
                secret_temp.pop(i)
                guess_temp.pop(i)
            i -= 1

        for color in guess_temp:
            if color in secret_temp:
                white_pegs += 1
                secret_temp.remove(color)

        feedback_count = 0
        for _ in range(black_pegs):
            loc = Location(self.active_row, self.FEEDBACK_COLS[feedback_count])
            self.add(BlackPeg(self.grid, loc), loc)
            feedback_count += 1
        for _ in range(white_pegs):
            loc = Location(self.active_row, self.FEEDBACK_COLS[feedback_count])
            self.add(WhitePeg(self.grid, loc), loc)
            feedback_count += 1

        if black_pegs == len(self.GUESS_COLS):
            self.set_message(f"Congratulations {self.player_name}, you win!")
            self.records.add_score(self.player_name, self.active_row)
            self.game_over = True
            self._stop()
            return

        self.active_row += 1

        self.repaint()
        self._step_nr.set(self._step_nr.get() + 1)

        if self.active_row > self.MAX_TRIES:

            secret_color_objects = [peg.secret_color for peg in self.secret_pegs]

            color_map = {
                RED : "RED", BLUE : "BLUE", YELLOW : "YELLOW",
                PINK : "PINK", GRAY : "GRAY", ORANGE : "ORANGE"
            }

            secret_color_names = [color_map.get(color, str(color)) for color in secret_color_objects]

            secret_code_str = ", ".join(secret_color_names)

            final_message = (f"Game over! \nYou have used all your allowed guesses and did not guess the correct color.\n"
                             f"The secret colors were: {secret_code_str}")

            self.set_message(final_message)

            self.game_over = True
            self._stop()
        else:
            self.set_message("Wrong Guess! Try again.")
            self._update_active_cells()

if __name__ == "__main__":

    filename_to_use = ""
    default_filename = "PlayersRecord.csv"

    if os.path.exists(default_filename):
        print("Default players record file found.")
        new_record_input = input("Do you want to create a new players record? (yes/no): ").lower()

        if new_record_input == 'yes':
            filename_to_use = PlayersRecord.find_next_filename()
            print(f"New players record will be created: {filename_to_use}")
        else:
            filename_to_use = PlayersRecord.find_latest_filename()
            print(f"Latest players record will be used: {filename_to_use}")
    else:
        filename_to_use = default_filename
        print(f"Default players record file not found, a new file will be created: {filename_to_use}")

    records = PlayersRecord(filename=filename_to_use)

    player_name = input("Please input player name: ")
    if not player_name :
        player_name = "Guest"

    game = Mastermind(player_name=player_name, records=records)
    game.start_gui()