"""Created by Florian Dandl, TUM, 2023"""
from __future__ import annotations
import typing as tp
import os
from tkinter import *
from tkinter.messagebox import showinfo
from tkinter.simpledialog import askinteger
from threading import Thread
from time import sleep
import numpy as np

from grids import Location, BoundedGrid
from world import GridWorld
from color import LIST_DEF_COLORS, LIST_DEF_COL_STR
if tp.TYPE_CHECKING:
    from grids import Grid
    from actors import Actor


class ImageDrawer:
    DEFAULT_CELL_SIZE = 48

    def __init__(self):
        self.memory = {}

    def draw_image(self, cell: GridCell, actor: Actor, col, direction: int, size: int):
        actor_cn = actor.__class__.__name__
        actor_p_cn = actor.__class__.__base__.__name__
        # check whether actor and specific color is already in memory
        if self.memory.get((actor_cn, col, direction, size)):
            im = self.memory[(actor_cn, col, direction, size)]
            image_id = cell.create_image(size//2, size//2, image=im, anchor="center")
        else:
            col_r = col.get_red()
            col_g = col.get_green()
            col_b = col.get_blue()
            # check whether file exists (first check with direction, then without)
            fig_f = os.path.join(f"figures/{actor_cn}_{direction}.gif")
            if not os.path.isfile(fig_f):
                fig_f = os.path.join(f"figures/{actor_cn}.gif")
            if not os.path.isfile(fig_f) and actor_p_cn is not None:
                fig_f = os.path.join(f"figures/{actor_p_cn}_{direction}.gif")
                if not os.path.isfile(fig_f):
                    fig_f = os.path.join(f"figures/{actor_p_cn}.gif")
            if os.path.isfile(fig_f):
                im = PhotoImage(file=fig_f)
                # re-coloring image
                if col is None:
                    col = actor.DEFAULT_COLOR
                if col != actor.DEFAULT_COLOR:
                    for y in range(im.height()):
                        for x in range(im.width()):
                            """ comment from Java program
                            // Use NTSC/PAL algorithm to convert RGB to gray level
                            // interpolate between tint and pixel color. Pixels with
                            // gray level 0.5 are colored with the tint color,
                            // white and black pixels stay unchanged.
                            // We use a quadratic interpolation function
                            // f(x) = 1 - 4 * (x - 0.5)^2 that has
                            // the property f(0) = f(1) = 0, f(0.5) = 1
                            """
                            old_r, old_g, old_b = im.get(x, y)
                            alpha = im.transparency_get(x, y)
                            # problem in image file: no value is interpreted as black
                            if alpha:
                                old_r, old_g, old_b = 255, 255, 255
                            lum = (0.2989 * old_r + 0.5866 * old_g + 0.1144 * old_b) / 255
                            scale = 1 - (4 * ((lum - 0.5) * (lum - 0.5)))
                            new_r = int(col_r * scale + (1 - scale) * old_r)
                            new_g = int(col_g * scale + (1 - scale) * old_g)
                            new_b = int(col_b * scale + (1 - scale) * old_b)
                            im.put("#%02x%02x%02x" % (new_r, new_g, new_b), (x,y))
                if size != self.DEFAULT_CELL_SIZE:
                    sample_rate = int(np.ceil(self.DEFAULT_CELL_SIZE / size))
                    im = im.subsample(sample_rate)
                image_id = cell.create_image(size//2, size//2, image=im, anchor="center")
                # due to garbage collection, the photo image needs to be saved in a variable!
                self.memory[(actor_cn, col, direction, size)] = im
            else:
                print(f"WARNING: Could not find figure for actor class {actor_cn}")
                rep_str = actor_cn[:8]
                Label(master=cell, text=rep_str)
                image_id = None
                im = None
        return image_id, im


im_drawer = ImageDrawer()


class GridCell(Canvas):
    """This class either shows an empty cell or a picture/default text for a specific actor."""
    image = None
    image_id = None

    def __init__(self, loc: Location, **kwargs):
        super().__init__(**kwargs)
        self.loc = loc
        self.master = kwargs["master"]
        self.size = min(kwargs["width"], kwargs["height"])

    def get_location(self):
        return self.loc

    def get_master(self):
        return self.master

    def draw(self, actor=None):
        # remove old
        if self.image_id is not None:
            self.delete(self.image_id)
            self.image_id = None
        # possibly add new
        if actor is not None:
            global im_drawer
            self.image_id, self.image = im_drawer.draw_image(self, actor, actor.color, actor.direction, self.size)


class GridFrame(Frame):
    """This class visualizes the grid for a specific simulation instance."""
    DEFAULT_CELL_WIDTH = 48
    DEFAULT_CELL_HEIGHT = 48

    def __init__(self, master: Frame, grid: Grid, screen_width: int, screen_height: int, **kwargs):
        super().__init__(**kwargs)
        self.grid = grid
        self.nr_cols = grid.get_num_cols()
        self.nr_rows = grid.get_num_rows()
        self.cells = {}
        # case 1: no grid
        if self.grid is None:
            w = GridWorld.DEFAULT_COLS * (self.DEFAULT_CELL_WIDTH + 2)
            h = GridWorld.DEFAULT_ROWS * (self.DEFAULT_CELL_HEIGHT + 2)
            self.display = Canvas(master=self, width=w, height=h, bg="white", relief=SUNKEN)
            self.display.pack()
        else:
            exp_width = self.nr_cols * (self.DEFAULT_CELL_WIDTH + 2)
            exp_height = self.nr_rows * (self.DEFAULT_CELL_HEIGHT + 2)
            # case 2a: bounded grid
            cell_width = self.DEFAULT_CELL_WIDTH
            if exp_width < 0:
                x_scrollbar = True
            elif exp_width > screen_width - 150:
                cell_width = int((screen_width - 150)/ self.nr_cols)
            cell_height = self.DEFAULT_CELL_HEIGHT
            if exp_height < 0:
                y_scrollbar = True
            elif exp_height > screen_height - 250:
                cell_height = int((screen_height - 250) / self.nr_rows)
            cell_dim = min(cell_height, cell_width)
            if self.nr_cols > 0 and self.nr_rows > 0:
                for i in range(self.nr_rows):
                    for j in range(self.nr_cols):
                        loc = Location(i, j)
                        self.cells[loc] = GridCell(loc, master=self, width=cell_dim,
                                                   height=cell_dim, relief=RIDGE, bd=1, bg="white",
                                                   highlightbackground="red", highlightthickness=0)
                        # tkinter grid() method has different indexing than location!
                        self.cells[loc].grid(row=i, column=j)
            else:
                # case 2b: unbounded grid -> not necessary for this course
                raise NotImplemented("Unbound grid not implemented in this GUI!")
                # case 3a: x-scrollbar necessary -> not necessary for this course
                # case 3b: y-scrollbar necessary -> not necessary for this course
        self.repaint()

    def get_grid(self):
        return self.grid

    def select_location(self, loc: Location):
        self.cells[loc].configure(bd=1, highlightthickness=1)

    def deselect_location(self, loc: Location):
        if loc is not None:
            self.cells[loc].configure(bd=1, highlightthickness=0)

    def repaint(self):
        if self.nr_rows > 0 and self.nr_cols > 0:
            # case 1: bounded grid
            for loc, grid_cell in self.cells.items():
                actor = self.grid.get(loc)
                grid_cell.draw(actor)
        else:
            # case 2: unbounded grid -> not necessary for this course
            raise NotImplemented("Unbounded grid is not implemented in the GUI!")


class GridWorldWithGUI(GridWorld):
    DEFAULT_MSG = "Right click on a grid location to construct or manipulate an actor."

    """This class defines the general GUI for Gridworld."""
    def __init__(self, rs=42):
        super().__init__(rs=rs)
        # set up tkinter
        # --------------
        self.mf = Tk()
        self.mf.title("GridWorld")
        # set up variables
        # ----------------
        self.help_text = StringVar()
        self.help_text.set(f"Welcome to GridWorld!\n{self.DEFAULT_MSG}")
        self.run = IntVar()
        self.run.set(0)
        self.frequency = IntVar()
        self.frequency.set(1)
        self.selected_location = None
        self._step_nr = IntVar()
        self._step_nr.set(0)
        self.__active_cells_for_menu: tp.Optional[set[list[tuple]]] = None
        # menu
        # ----
        self.main_menu = Menu(master=self.mf)
        self.world_menu = Menu(master=self.main_menu)
        self.main_menu.add_cascade(label="World", menu=self.world_menu)
        self.world_menu.add_command(label="Reset grid", command=self._reset_grid)
        self.world_menu.add_command(label="Create new grid", command=self._create_new_grid)
        self.world_menu.add_separator()
        self.world_menu.add_command(label="Quit", command=self._quit)
        self.location_menu = Menu(master=self.main_menu)
        self.main_menu.add_cascade(label="Location", menu=self.location_menu)
        self.location_menu.add_command(label="Up", command=self._move_up)
        self.location_menu.add_command(label="Down", command=self._move_down)
        self.location_menu.add_command(label="Left", command=self._move_left)
        self.location_menu.add_command(label="Right", command=self._move_right)
        self.location_menu.add_separator()
        # add command to open context menu at current location
        self.help_menu = Menu(master=self.main_menu)
        self.main_menu.add_cascade(label="Help", menu=self.help_menu)
        self.help_menu.add_command(label="About Gridworld...", command=self._open_about_window)
        # 1) license
        # 2) about
        # 3) ...
        self.mf.configure(menu=self.main_menu)
        # context menus
        # -------------
        self.c_menu = None
        self.col_menu = None
        # help text frame
        # ---------------
        info_frame = Frame(master=self.mf, bd=1, relief=GROOVE)
        info_bg_color = "#ffff99"
        Label(textvariable=self.help_text, bg=info_bg_color).pack(fill=X, padx=10)
        info_frame.pack(pady=5)
        # grid with actors (possibly with scrollbars)
        # -------------------------------------------
        self.screen_width = self.mf.winfo_screenwidth()
        self.screen_height = self.mf.winfo_screenheight()
        self.main_frame = Frame(master=self.mf)
        self.frame = GridFrame(self.main_frame, self.grid, self.screen_width, self.screen_height)
        self.frame.pack()
        self.main_frame.pack(padx=5, pady=5)
        # bottom frame
        # ------------
        self._create_bot_frame()
        # bind methods
        # ------------
        self.mf.bind('<KeyPress>', self._move_by_keyboard)
        self.mf.bind('<Button-1>', self._left_click)
        self.mf.bind('<Button-3>', self._right_click)

    def start_gui(self):
        self.mf.mainloop()

    def set_active_cells_for_menu(self, combinations: tp.Optional[list[tuple]] = None):
        """Set the active cells for showing the context menu.
        :param combinations: A list of tuples, where each tuple contains two integers (row, column). If it is not None,
        then all cells are active. If it is an empty list, no cells are active."""

        if combinations is None:
            self.__active_cells_for_menu = None
        else:
            assert isinstance(combinations, list), ("Combinations for active cells must be a list of tuples for rows "
                                                    "and columns. The given type is ") + str(type(combinations))
            for comb in combinations:
                assert isinstance(comb, tuple) and len(comb)==2, ("Each entry of the list must be a tuple of size 2 for "
                                                                  "rows and columns. The given size and entry type "
                                                                  "are: ") + str(len(comb)) + ", " + str(type(comb))
                for x in comb:
                    assert isinstance(x, int), ("All tuple entries must be integers; provided type for " + str(x) +
                                                " is " + str(type(x)))
            self.__active_cells_for_menu = combinations

    @GridWorld.grid.setter
    def grid(self, new_grid: Grid):
        if new_grid != self._grid:
            self._grid = new_grid
            if self.frame:
                self.frame.destroy()
            self.frame = None
            self.repaint()
        self.bot_frame.destroy()
        self._create_bot_frame()

    def set_message(self, msg: str):
        self.help_text.set(msg)

    def repaint(self):
        if self.frame is None:
            self.frame = GridFrame(self.main_frame, self.grid, self.screen_width, self.screen_height)
            self.frame.pack()
        self.frame.repaint()

    def add(self, actor: Actor, loc: Location = None):
        super().add(actor, loc)
        self.repaint()

    def remove(self, loc: Location) -> tp.Optional[Actor]:
        tmp = super().remove(loc)
        self.repaint()
        return tmp

    def _create_bot_frame(self):
        self.bot_frame = Frame(master=self.mf, bd=1, relief=GROOVE)
        Button(master=self.bot_frame, text="Step", command=self.step, relief=RAISED).pack(side=LEFT, padx=5, fill=Y)
        Button(master=self.bot_frame, text="Run", command=self._run, relief=RAISED).pack(side=LEFT, padx=5, fill=Y)
        Button(master=self.bot_frame, text="Stop", command=self._stop, relief=RAISED).pack(side=LEFT, padx=5, fill=Y)
        Label(master=self.bot_frame, textvariable=self._step_nr).pack(side=LEFT, padx=50, fill=Y)
        Label(master=self.bot_frame, text="Fast").pack(side=RIGHT, padx=5)
        self.sim_speed_scale = Scale(master=self.bot_frame, orient=HORIZONTAL, length=50, from_=1, to=50,
                                     command=self._set_sim_speed)
        self.sim_speed_scale.pack(side=RIGHT, padx=1)
        Label(master=self.bot_frame, text="Slow").pack(side=RIGHT, padx=5)
        self.bot_frame.pack(fill=X, padx=10, pady=10)

    def _move_by_keyboard(self, event):
        #print(self.selected_location, (old_x, old_y))
        if event.keysym == "Up":
            self._move_up()
        elif event.keysym == "Down":
            self._move_down()
        elif event.keysym == "Left":
            self._move_left()
        elif event.keysym == "Right":
            self._move_right()

    def _get_selected_pos(self):
        if self.selected_location is None:
            return 0, 0
        else:
            return self.selected_location.get_row(), self.selected_location.get_col()

    def _move_selection(self, new_location: Location):
        if self.selected_location is None or new_location != self.selected_location:
            if self.selected_location is not None:
                self.frame.deselect_location(self.selected_location)
            self.frame.select_location(new_location)
            self.selected_location = new_location

    def _move_up(self):
        old_y, old_x = self._get_selected_pos()
        new_y = max(old_y - 1, 0)
        new_location = Location(new_y, old_x)
        self._move_selection(new_location)

    def _move_down(self):
        old_y, old_x = self._get_selected_pos()
        new_y = min(old_y + 1, self.grid.get_num_rows())
        new_location = Location(new_y, old_x)
        self._move_selection(new_location)

    def _move_left(self):
        old_y, old_x = self._get_selected_pos()
        new_x = max(old_x - 1, 0)
        new_location = Location( old_y, new_x)
        self._move_selection(new_location)

    def _move_right(self):
        old_y, old_x = self._get_selected_pos()
        new_x = min(old_x + 1, self.grid.get_num_cols())
        new_location = Location(old_y, new_x)
        self._move_selection(new_location)

    def _left_click(self, event):
        w = event.widget
        self.frame.deselect_location(self.selected_location)
        if isinstance(w, GridCell):
            new_location = w.get_location()
            self._move_selection(new_location)

    def _right_click(self, event):
        self._left_click(event)
        self._create_context_menu(event)

    def _create_context_menu(self, event=None):
        """Open context menu with options that depend on the state of the selected field"""
        # check https://stackoverflow.com/questions/12014210/tkinter-app-adding-a-right-click-context-menu
        if self.grid is None or self.selected_location is None:
            return
        self.c_menu = Menu(self.mf, tearoff=0)
        # check if active cells are used and if the current cell is active. If the active cells variable is Nonw, then
        # show the menu for all cells.
        current_cell = (self.selected_location.row, self.selected_location.col)
        if self.__active_cells_for_menu is None or current_cell in self.__active_cells_for_menu:
            if self.selected_location in self.grid.get_occupied_locations():
                actor = self.grid.get(self.selected_location)
                self.c_menu.add_command(label=f"{str(actor)}", command=self._do_nothing)
                self.c_menu.add_separator()
                self.c_menu.add_command(label=f"act()", command=self.single_act)
            else:
                for actor_class in self._get_occupant_classes():
                    self.c_menu.add_command(label=f"{actor_class.__name__}()",
                                            command=self.create_new_actor_f(actor_class, self.selected_location))
                    casc = Menu()
                    for i in range(len(LIST_DEF_COLORS)):
                        col = LIST_DEF_COLORS[i]
                        col_name = LIST_DEF_COL_STR[i]
                        casc.add_command(label=col_name,
                                         command=self.create_new_actor_col_f(actor_class, self.selected_location, col))
                    self.c_menu.add_cascade(label=f"{actor_class.__name__}(color)", menu=casc)
                    self.c_menu.add_separator()
        if event is not None:
            try:
                self.c_menu.tk_popup(event.x_root, event.y_root, 0)
            finally:
                self.c_menu.grab_release()

    def _run(self):
        # https://stackoverflow.com/questions/27050492/how-do-you-create-a-tkinter-gui-stop-button-to-break-an-infinite-loop
        self.run.set(1)
        Thread(target=self._loop).start()

    def _loop(self):
        while self.run.get() == 1:
            # IMPORTANT: use time module! tkinter after() method actually blocks the main frame!
            self.step()
            # next_loop = int(1000 / self.freq.get())
            # self.mf.after(next_loop)
            sleep(1/self.frequency.get())

    def _stop(self):
        self.run.set(0)

    def step(self):
        step_nr = self._step_nr.get()
        super().step()
        self.repaint()
        self._step_nr.set(step_nr + 1)

    def _set_sim_speed(self, event):
        self.frequency.set(int(self.sim_speed_scale.get()))

    def _do_nothing(self):
        pass

    def _create_new_grid(self):
        nr_rows = askinteger("row", "Enter the number of rows.")
        nr_cols = askinteger("col", "Enter the number of cols.")
        if nr_rows < 1 or nr_cols < 1:
            raise Warning("")
        new_grid = BoundedGrid(nr_rows, nr_cols)
        self._reset_grid()
        self.grid = new_grid

    def _reset_grid(self):
        self.frame.deselect_location(self.selected_location)
        self.selected_location = None
        self._step_nr.set(0)
        for loc in self.grid.get_occupied_locations():
            self.remove(loc)

    def _quit(self):
        self.mf.destroy()

    def create_new_actor_f(self, actor_class, loc: Location):
        new_actor = actor_class(None, loc, loc.NORTH)
        return lambda: self.add(new_actor, loc)

    def create_new_actor_col_f(self, actor_class, loc: Location, col):
        new_actor = actor_class(None, loc, loc.NORTH, col)
        return lambda: self.add(new_actor, loc)

    def single_act(self):
        actor = self.grid.get(self.selected_location)
        actor.act()
        self.repaint()

    @staticmethod
    def _open_about_window():
        showinfo("About Gridworld", "You can select a grid location with left click.\n\n"
                                    "Right click on the selected grid to choose from the available methods on that"
                                    " location.\n\n"
                                    "The 'step', 'run' and 'stop' buttons in the bottom refer to global actions,"
                                    " i.e. the act()-method on all grid cells.")


if __name__ == '__main__':
    grid_world = GridWorldWithGUI()
    grid_world.start_gui()
