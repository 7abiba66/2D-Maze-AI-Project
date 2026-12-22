import tkinter as tk
from tkinter import ttk

from Maze import Maze, MazeLocation, Cell
from generic_search import dfs, bfs, a_star_search, manhattan_distance, euclidean_distance

CELL_SIZE = 40
COLORS = {
    Cell.EMPTY: "#ffffff",
    Cell.BLOCKED: "#2b2b2b",
    Cell.START: "#2ecc71",
    Cell.GOAL: "#e74c3c",
    Cell.PATH: "#f1c40f",
}


class MazeGUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Maze Solver")
        self.maze: Maze | None = None
        self.path: list[MazeLocation] = []
        self.busy = False

        top = ttk.Frame(root, padding=8)
        top.pack(fill="x")

        ttk.Label(top, text="Rows:").pack(side="left")
        self.rows_var = tk.IntVar(value=10)
        ttk.Spinbox(top, from_=5, to=30, width=4, textvariable=self.rows_var).pack(side="left", padx=(2, 8))

        ttk.Label(top, text="Cols:").pack(side="left")
        self.cols_var = tk.IntVar(value=10)
        ttk.Spinbox(top, from_=5, to=30, width=4, textvariable=self.cols_var).pack(side="left", padx=(2, 8))

        ttk.Label(top, text="Sparseness:").pack(side="left")
        self.sparse_var = tk.DoubleVar(value=0.15)
        ttk.Spinbox(top, from_=0.05, to=0.6, increment=0.05, width=5,
                    textvariable=self.sparse_var).pack(side="left", padx=(2, 8))

        self.buttons: list[ttk.Button] = []
        for text, cmd in [
            ("New Maze", self.new_maze),
            ("DFS", lambda: self.solve("DFS")),
            ("BFS", lambda: self.solve("BFS")),
            ("A* Manhattan", lambda: self.solve("A* Manhattan")),
            ("A* Euclidean", lambda: self.solve("A* Euclidean")),
            ("Clear", self.clear_path),
        ]:
            b = ttk.Button(top, text=text, command=cmd)
            b.pack(side="left", padx=2)
            self.buttons.append(b)

        self.canvas = tk.Canvas(root, bg="#cccccc", highlightthickness=0)
        self.canvas.pack(padx=8, pady=4)

        self.status = tk.StringVar(value="Press 'New Maze' or pick an algorithm.")
        ttk.Label(root, textvariable=self.status, padding=8).pack(fill="x")

        self.new_maze()

    def set_busy(self, value: bool) -> None:
        self.busy = value
        for b in self.buttons:
            b.state(["disabled"] if value else ["!disabled"])

    def new_maze(self) -> None:
        rows = max(5, min(30, self.rows_var.get()))
        cols = max(5, min(30, self.cols_var.get()))
        sparse = self.sparse_var.get()
        self.maze = Maze(
            row=rows,
            column=cols,
            sparseness=sparse,
            start=MazeLocation(0, 0),
            goal=MazeLocation(rows - 1, cols - 1),
        )
        self.path = []
        self.canvas.config(width=cols * CELL_SIZE, height=rows * CELL_SIZE)
        self.draw()
        self.status.set("New maze generated.")

    def draw(self) -> None:
        self.canvas.delete("all")
        for r, row in enumerate(self.maze.grid):
            for c, cell in enumerate(row):
                x1, y1 = c * CELL_SIZE, r * CELL_SIZE
                x2, y2 = x1 + CELL_SIZE, y1 + CELL_SIZE
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=COLORS[cell], outline="#bbbbbb")
                if cell == Cell.START:
                    self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text="S",
                                            font=("Arial", 14, "bold"), fill="white")
                elif cell == Cell.GOAL:
                    self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text="G",
                                            font=("Arial", 14, "bold"), fill="white")

    def clear_path(self) -> None:
        if self.busy:
            return
        if self.path:
            self.maze.Clear(self.path)
            self.path = []
        self.draw()
        self.status.set("Path cleared.")

    def solve(self, algo: str) -> None:
        if self.busy:
            return
        self.clear_path()

        if algo == "DFS":
            solution = dfs(self.maze)
        elif algo == "BFS":
            solution = bfs(self.maze)
        elif algo == "A* Manhattan":
            solution = a_star_search(self.maze, manhattan_distance(self.maze._goal))
        else:
            solution = a_star_search(self.maze, euclidean_distance(self.maze._goal))

        if solution is None:
            self.status.set(f"{algo}: No solution found!")
            return

        self.path = solution
        self.set_busy(True)
        self.animate(solution, 0, algo)

    def animate(self, solution: list[MazeLocation], i: int, algo: str) -> None:
        if i < len(solution):
            ml = solution[i]
            if self.maze.grid[ml.row][ml.column] == Cell.EMPTY:
                self.maze.grid[ml.row][ml.column] = Cell.PATH
            self.draw()
            self.root.after(40, self.animate, solution, i + 1, algo)
        else:
            self.maze.Mark(solution)  
            self.draw()
            self.set_busy(False)
            self.status.set(f"{algo}: solution found! Path length = {len(solution)} cells.")


if __name__ == "__main__":
    root = tk.Tk()
    MazeGUI(root)
    root.mainloop()