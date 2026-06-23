# pathfinding.py

import heapq
import math

def get_dist(a, b):
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)

def heuristic(a, b):
    dx = abs(a[0] - b[0])
    dy = abs(a[1] - b[1])
    return 1.0 * (dx + dy) + (1.414 - 2.0 * 1.0) * min(dx, dy)

def get_astar_path(start, goal, obstacles, width, height, max_steps=500):
    start = (int(start[0]), int(start[1]))
    goal = (int(goal[0]), int(goal[1]))
    if start == goal: return []
    neighbors = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)]
    closed_set = set()
    came_from = {}
    gscore = {start: 0}
    fscore = {start: heuristic(start, goal)}
    open_heap = [(fscore[start], start)]
    steps = 0

    while open_heap:
        steps += 1
        if steps > max_steps: return []
        
        current = heapq.heappop(open_heap)[1]
        if current == goal:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.reverse()
            return path
            
        closed_set.add(current)
        for dx, dy in neighbors:
            nxt = (current[0] + dx, current[1] + dy)
            if not (0 <= nxt[0] < width and 0 <= nxt[1] < height): continue
            if nxt in obstacles or nxt in closed_set: continue
            if dx != 0 and dy != 0:
                if (current[0] + dx, current[1]) in obstacles or (current[0], current[1] + dy) in obstacles: continue
            
            move_cost = 1.414 if dx != 0 and dy != 0 else 1.0
            tentative_gscore = gscore[current] + move_cost
            if tentative_gscore < gscore.get(nxt, float("inf")):
                came_from[nxt] = current
                gscore[nxt] = tentative_gscore
                fscore[nxt] = tentative_gscore + heuristic(nxt, goal)
                heapq.heappush(open_heap, (fscore[nxt], nxt))
    return []
