import tkinter as tk
from tkinter import ttk

from Maze import Maze, MazeLocation, Cell
from generic_search import dfs, bfs, a_star_search, manhattan_distance, euclidean_distance

MAX_CELL_SIZE = 40
MAX_CANVAS_HEIGHT = 600
EXPLORED_COLOR = "#aed6f1"
DELAY_MS = 25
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
        self.rects = {}  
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

        self.status = tk.StringVar()
        ttk.Label(root, textvariable=self.status, padding=8).pack(fill="x")

        self.new_maze()  

    def set_busy(self, value: bool) -> None:
        self.busy = value
        for b in self.buttons:
            b.state(["disabled"] if value else ["!disabled"])

    def new_maze(self) -> None:
        rows = max(5, min(30, self.rows_var.get()))
        cols = max(5, min(30, self.cols_var.get()))
        self.maze = Maze(
            row=rows,
            column=cols,
            sparseness=self.sparse_var.get(),
            start=MazeLocation(0, 0),
            goal=MazeLocation(rows - 1, cols - 1),
        )
        self.draw()
        self.status.set("New maze generated. Pick an algorithm.")

    def draw(self) -> None:
        rows, cols = len(self.maze.grid), len(self.maze.grid[0])
        size = min(MAX_CELL_SIZE, MAX_CANVAS_HEIGHT // max(rows, cols))
        self.canvas.config(width=cols * size, height=rows * size)
        self.canvas.delete("all")
        self.rects = {}
        for r, row in enumerate(self.maze.grid):
            for c, cell in enumerate(row):
                x, y = c * size, r * size
                self.rects[MazeLocation(r, c)] = self.canvas.create_rectangle(
                    x, y, x + size, y + size, fill=COLORS[cell], outline="#bbbbbb")
                if cell in (Cell.START, Cell.GOAL):
                    self.canvas.create_text(x + size / 2, y + size / 2, text=cell.value,
                                            font=("Arial", size // 3, "bold"), fill="white")

    def clear_path(self) -> None:
        if self.busy:
            return
        self.draw()  
        self.status.set("Cleared.")

    def run_search(self, algo: str):
        """Run a search and also record the order in which cells were explored."""
        explored = []
        original_goal_test = self.maze.goal_test

        def recording_goal_test(ml):
            explored.append(ml)
            return original_goal_test(ml)

        self.maze.goal_test = recording_goal_test
        try:
            if algo == "DFS":
                solution = dfs(self.maze)
            elif algo == "BFS":
                solution = bfs(self.maze)
            elif algo == "A* Manhattan":
                solution = a_star_search(self.maze, manhattan_distance(self.maze._goal))
            else:
                solution = a_star_search(self.maze, euclidean_distance(self.maze._goal))
        finally:
            del self.maze.goal_test  
        return solution, explored

    def solve(self, algo: str) -> None:
        if self.busy:
            return
        self.draw()
        solution, explored = self.run_search(algo)

        steps = [(ml, EXPLORED_COLOR) for ml in explored]
        if solution is None:
            message = f"{algo}: no solution. Explored {len(explored)} cells."
        else:
            steps += [(ml, COLORS[Cell.PATH]) for ml in solution]
            message = f"{algo}: explored {len(explored)} cells, path length {len(solution)} cells."

        self.set_busy(True)
        self.status.set(f"{algo}: searching...")
        self.animate(steps, 0, message)

    def animate(self, steps, i: int, message: str) -> None:
        if i < len(steps):
            ml, color = steps[i]
            if self.maze.grid[ml.row][ml.column] == Cell.EMPTY:  
                self.canvas.itemconfig(self.rects[ml], fill=color)
            self.root.after(DELAY_MS, self.animate, steps, i + 1, message)
        else:
            self.set_busy(False)
            self.status.set(message)


if __name__ == "__main__":
    root = tk.Tk()
    MazeGUI(root)
    root.mainloop()
