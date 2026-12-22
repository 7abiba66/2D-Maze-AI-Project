from math import sqrt
from typing import List, Callable, Optional, NamedTuple

# DFS Implementation
def dfs(maze):
    visited =[]
    stack =[[maze._start]]
    while stack:
        path = stack.pop()
        node=path[-1]
        if node in visited:
            continue
        visited.append(node)
        if maze.goal_test(node):
            return path
        else:
            adjacent_nodes = maze.successors(node)
            for node2 in adjacent_nodes:
                if node2 not in visited:
                    new_path=path.copy()
                    new_path.append(node2)
                    stack.append(new_path)
    return None

# **************************************************************

# BFS Implementation
def bfs(maze):
    visited = []
    queue = [[maze._start]]
    while queue:
        path = queue.pop(0)
        node = path[-1]
        if node in visited:
            continue
        visited.append(node)
        if maze.goal_test(node):
            return path
        else:
            adjacent_nodes = maze.successors(node)
            for node2 in adjacent_nodes:
                if node2 not in visited:
                    new_path = path.copy()
                    new_path.append(node2)
                    queue.append(new_path)
    return None

# ****************************************************************
# A* Heuristics Implementaion

def manhattan_distance(goal):
    def distance(ml):
        xdist:int=abs(ml.column-goal.column)
        ydist:int =abs(ml.row -goal.row)
        return(xdist + ydist)
    return distance

# or

def euclidean_distance(goal):
    def distance(ml):
        xdist:int=ml.column-goal.column
        ydist:int =ml.row -goal.row
        return sqrt((xdist*xdist)+(ydist*ydist))
    return distance

# *****************************
# A*  Algorithm

def a_star_search(maze, heuristic):
    visited = []
    Priority_queue = [[maze._start]]

    def f_cost(path):
        g=len(path)-1
        h=heuristic(path[-1])
        return g+h
    
    while Priority_queue:
        Priority_queue.sort(key=f_cost) 
        path = Priority_queue.pop(0) 
        node = path[-1]

        if node in visited:
            continue
        visited.append(node)

        if maze.goal_test(node):
            return path
        else:
            adjacent_nodes = maze.successors(node)
            for node2 in adjacent_nodes:
                if node2 not in visited:
                 new_path = path.copy()
                 new_path.append(node2)
                 Priority_queue.append(new_path)
    return None
