from enum import Enum #for named const values
from typing import List, Callable, Optional, NamedTuple #for annotating datatypes
import random
from math import sqrt 
from generic_search import dfs, bfs, a_star_search, manhattan_distance, euclidean_distance

class Cell(str, Enum): # a cell may have 5 states, this form is safer for using them
    BLOCKED = "x"
    EMPTY = " "
    PATH = "*"
    START = "S"
    GOAL = "G"

class MazeLocation(NamedTuple): # a tuple for any location on the grid, (x,y)
    row:int 
    column:int

class Maze:
    # a constructor that gives the maze by deafault these values
    def __init__(self, row:int = 10, column:int = 10, sparseness:float = 0.15, start:MazeLocation = MazeLocation(0,0), goal:MazeLocation = MazeLocation(9,9)) -> None:
        #definig the maze's variables/attributes:
        self._row : int = row
        self._column : int = column 
        self._sparseness : float = sparseness
        self._start : MazeLocation = start
        self._goal : MazeLocation = goal

        #filling all cells with " ":
        self.grid:list[list[Cell]] = [[Cell.EMPTY for c in range (column)] for r in range (row)]
        #putting "x" in random cells:
        self.randomly_fill(row, column, sparseness)

        #setting the start and goal cells:
        self.grid[start.row][start.column] = Cell.START
        self.grid[goal.row][goal.column] = Cell.GOAL


    def randomly_fill (self, rows:int, columns:int, sparsenesses:float): #used in the constructor for putting "x" in random cells
        for r in range (rows):
            for c in range (columns):
                if random.uniform(0, 1.5) < sparsenesses:
                    self.grid[r][c]  = Cell.BLOCKED

    def __str__ (self) -> str: #to display the maze
        output : str = ""
        for row in self.grid:
            output += "".join([c.value for c in row]) + "\n"
        return output 

    def goal_test(self, ml:MazeLocation) -> bool: #"is this maze location the goal's location?"
        return ml == self._goal

    def successors(self, ml : MazeLocation) -> list[MazeLocation]: #available cells to move to
        locations : list [MazeLocation] = []
        if ml.row+1 < self._row and self.grid[ml.row + 1][ml.column] != Cell.BLOCKED:
            locations.append(MazeLocation(ml.row+1, ml.column))

        if ml.row-1 >= 0 and self.grid[ml.row - 1][ml.column] != Cell.BLOCKED:
                    locations.append(MazeLocation(ml.row-1, ml.column))

        if ml.column+1 < self._column and self.grid[ml.row][ml.column+1] != Cell.BLOCKED:
                    locations.append(MazeLocation(ml.row, ml.column+1))

        if ml.column-1 >= 0 and self.grid[ml.row][ml.column-1] != Cell.BLOCKED:
                    locations.append(MazeLocation(ml.row, ml.column-1))

        return locations

    def Mark (self, path : list[MazeLocation]): #"mark this list of maze locations as a path", by filling its cells with "*"s
        for ml in path:
            self.grid[ml.row][ml.column] = Cell.PATH
        self.grid[self._start.row][self._start.column] = Cell.START
        self.grid[self._goal.row][self._goal.column] = Cell.GOAL


    def Clear (self, path : list [MazeLocation]): #"clear this list of maze locations from the *s in them", same code as the Mark function but instead of => "= Cell.PATH" it's => "= Cell.EMPTY"
        for ml in path:
            self.grid[ml.row][ml.column] = Cell.EMPTY
        self.grid[self._start.row][self._start.column] = Cell.START
        self.grid[self._goal.row][self._goal.column] = Cell.GOAL



if __name__ == "__main__":
    
    # Generate maze
    m: Maze = Maze()
    # Display original maze
    print("Original Maze:")
    print(m)
    # Apply DFS
    solution = dfs(m)
    # Check the result
    if solution is not None:
        print("Solution found!")
        # Mark the solution
        m.Mark(solution)
        # Display maze with solution
        print("Maze with DFS solution:")
        print(m)
        # Clear the solution
        m.Clear(solution)
    else:
        print("No solution found by DFS!")


    # Apply BFS
    solution = bfs(m)
    # Check the result
    if solution is not None:
        print("Solution found!")
        # Mark the solution
        m.Mark(solution)
        # Display maze with solution
        print("Maze with BFS solution:")
        print(m)
        # Clear the solution
        m.Clear(solution)
    else:
        print("No solution found by BFS!")


    # Apply A* with Manhattan
    solution = a_star_search(m, manhattan_distance(m._goal))
    if solution is not None:
        print("Solution found!")

        m.Mark(solution)

        print("Maze with A* solution:")
        print(m)

        m.Clear(solution)
    else:
        print("No solution found by A*!")

    # Apply A* with Euclidean
        solution = a_star_search(m, euclidean_distance(m._goal))
        if solution is not None:
            print("Solution found!")
    
            m.Mark(solution)
            
            print("Maze with A* solution:")
            print(m)
    
            m.Clear(solution)
        else:
            print("No solution found by A*!")
