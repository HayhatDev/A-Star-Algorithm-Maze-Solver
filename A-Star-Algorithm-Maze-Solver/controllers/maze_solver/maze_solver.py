

import heapq
import math
import random
import sys

from controller import Supervisor

# ---------------------------------------------------------------------------
# Maze configuration
# ---------------------------------------------------------------------------
MAZE_SIZE = 11          
CELL_SIZE = 1.0         
WALL_HEIGHT = 0.08    
WALL_THICKNESS = 0.02 
START_CELL = (0, 0)
GOAL_CELL = (MAZE_SIZE - 1, MAZE_SIZE - 1)
HALF = (MAZE_SIZE - 1) / 2.0

# Motion tuning
MAX_SPEED = 6.28          # rad/s, e-puck wheel motor limit
FORWARD_SPEED = 3.5       # rad/s cruising speed while driving straight
TURN_SPEED = 2.0          # rad/s while rotating in place
POSITION_TOLERANCE = 0.03  # meters: close enough to a waypoint
ANGLE_TOLERANCE = 0.05     # radians: close enough to the target heading

# Directions: name -> (row delta, col delta, opposite wall name)
DIRS = {
    "N": (-1, 0, "S"),
    "S": (1, 0, "N"),
    "E": (0, 1, "W"),
    "W": (0, -1, "E"),
}


# ---------------------------------------------------------------------------
# Maze data structure + generator
# ---------------------------------------------------------------------------
class Cell:

    __slots__ = ("walls", "visited")

    def __init__(self):
        self.walls = {"N": True, "S": True, "E": True, "W": True}
        self.visited = False


def generate_maze(size):

    grid = [[Cell() for _ in range(size)] for _ in range(size)]
    stack = [START_CELL]
    grid[START_CELL[0]][START_CELL[1]].visited = True

    while stack:
        r, c = stack[-1]
        candidates = []
        for direction, (dr, dc, opposite) in DIRS.items():
            nr, nc = r + dr, c + dc
            if 0 <= nr < size and 0 <= nc < size and not grid[nr][nc].visited:
                candidates.append((direction, dr, dc, opposite, nr, nc))

        if not candidates:
            stack.pop()
            continue

        direction, dr, dc, opposite, nr, nc = random.choice(candidates)
        grid[r][c].walls[direction] = False
        grid[nr][nc].walls[opposite] = False
        grid[nr][nc].visited = True
        stack.append((nr, nc))

    return grid


def print_maze(grid):
 
    size = len(grid)
    lines = ["[maze_solver] Generated maze (S = start, G = goal):", "_" * (size * 2 + 1)]
    for r in range(size):
        row = "|"
        for c in range(size):
            cell = grid[r][c]
            if (r, c) == START_CELL:
                south = "S"
            elif (r, c) == GOAL_CELL:
                south = "G"
            else:
                south = "_" if cell.walls["S"] else " "
            east = "|" if cell.walls["E"] else " "
            row += south + east
        lines.append(row)
    print("\n".join(lines))


# ---------------------------------------------------------------------------
# A* search
# ---------------------------------------------------------------------------
def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def open_neighbors(grid, cell):
    r, c = cell
    result = []
    for direction, (dr, dc, _opposite) in DIRS.items():
        if not grid[r][c].walls[direction]:
            result.append((r + dr, c + dc))
    return result


def astar(grid, start, goal):

    open_heap = [(heuristic(start, goal), 0, start)]
    came_from = {}
    g_score = {start: 0}
    closed = set()

    while open_heap:
        _f, g, current = heapq.heappop(open_heap)
        if current in closed:
            continue
        closed.add(current)

        if current == goal:
            path = [current]
            while current in came_from:
                current = came_from[current]
                path.append(current)
            path.reverse()
            return path

        for neighbor in open_neighbors(grid, current):
            tentative_g = g + 1
            if tentative_g < g_score.get(neighbor, math.inf):
                g_score[neighbor] = tentative_g
                came_from[neighbor] = current
                f_score = tentative_g + heuristic(neighbor, goal)
                heapq.heappush(open_heap, (f_score, tentative_g, neighbor))

    return None


# ---------------------------------------------------------------------------
# Maze <-> Webots world coordinate conversion
# ---------------------------------------------------------------------------
def maze_to_world(cell):

    row, col = cell
    x = (col - HALF) * CELL_SIZE
    y = (row - HALF) * CELL_SIZE
    return x, y


def world_to_maze(x, y):
    col = round(x / CELL_SIZE + HALF)
    row = round(y / CELL_SIZE + HALF)
    return row, col


# ---------------------------------------------------------------------------
# Procedural wall spawning (Supervisor API)
# ---------------------------------------------------------------------------
def _wall_vrml(name, x, y, z, size_x, size_y, size_z):
    return (
        "Solid {\n"
        f"  translation {x} {y} {z}\n"
        "  children [\n"
        "    Shape {\n"
        "      appearance PBRAppearance {\n"
        "        baseColor 0.55 0.55 0.62\n"
        "        roughness 0.85\n"
        "        metalness 0\n"
        "      }\n"
        f"      geometry Box {{ size {size_x} {size_y} {size_z} }}\n"
        "    }\n"
        "  ]\n"
        f'  name "{name}"\n'
        f"  boundingObject Box {{ size {size_x} {size_y} {size_z} }}\n"
        "}\n"
    )


def _marker_vrml(name, x, y, color):
    r, g, b = color
    return (
        "Solid {\n"
        f"  translation {x} {y} 0.001\n"
        "  children [\n"
        "    Shape {\n"
        f"      appearance PBRAppearance {{ baseColor {r} {g} {b} roughness 1 metalness 0 }}\n"
        "      geometry Cylinder { height 0.002 radius 0.3 }\n"
        "    }\n"
        "  ]\n"
        f'  name "{name}"\n'
        "}\n"
    )


def build_walls_in_world(supervisor, grid):

    root_children = supervisor.getRoot().getField("children")
    half_cell = CELL_SIZE / 2.0
    overlap = WALL_THICKNESS  # extends wall length slightly to close corner gaps
    count = 0

    for r in range(MAZE_SIZE):
        for c in range(MAZE_SIZE):
            cell = grid[r][c]
            cx, cy = maze_to_world((r, c))

            if cell.walls["N"]:
                wx, wy = cx, cy - half_cell
                root_children.importMFNodeFromString(-1, _wall_vrml(
                    f"wall_{count}", wx, wy, WALL_HEIGHT / 2,
                    CELL_SIZE + overlap, WALL_THICKNESS, WALL_HEIGHT))
                count += 1

            if cell.walls["W"]:
                wx, wy = cx - half_cell, cy
                root_children.importMFNodeFromString(-1, _wall_vrml(
                    f"wall_{count}", wx, wy, WALL_HEIGHT / 2,
                    WALL_THICKNESS, CELL_SIZE + overlap, WALL_HEIGHT))
                count += 1


            if r == MAZE_SIZE - 1 and cell.walls["S"]:
                wx, wy = cx, cy + half_cell
                root_children.importMFNodeFromString(-1, _wall_vrml(
                    f"wall_{count}", wx, wy, WALL_HEIGHT / 2,
                    CELL_SIZE + overlap, WALL_THICKNESS, WALL_HEIGHT))
                count += 1

            if c == MAZE_SIZE - 1 and cell.walls["E"]:
                wx, wy = cx + half_cell, cy
                root_children.importMFNodeFromString(-1, _wall_vrml(
                    f"wall_{count}", wx, wy, WALL_HEIGHT / 2,
                    WALL_THICKNESS, CELL_SIZE + overlap, WALL_HEIGHT))
                count += 1

    sx, sy = maze_to_world(START_CELL)
    gx, gy = maze_to_world(GOAL_CELL)
    root_children.importMFNodeFromString(-1, _marker_vrml("start_marker", sx, sy, (0.2, 0.8, 0.3)))
    root_children.importMFNodeFromString(-1, _marker_vrml("goal_marker", gx, gy, (0.85, 0.2, 0.2)))

    return count


# ---------------------------------------------------------------------------
# Driving the robot along the A* path
# ---------------------------------------------------------------------------
def get_heading(robot_node):

    m = robot_node.getOrientation()  
    fx, fy = m[0], m[3]
    return math.atan2(fy, fx)


def angle_diff(target, current):
    diff = target - current
    while diff > math.pi:
        diff -= 2 * math.pi
    while diff < -math.pi:
        diff += 2 * math.pi
    return diff


def drive_to(supervisor, robot_node, gps, left_motor, right_motor, target_xy, timestep):
    tx, ty = target_xy
    while supervisor.step(timestep) != -1:
        x, y, _z = gps.getValues()
        dx, dy = tx - x, ty - y
        distance = math.hypot(dx, dy)

        if distance < POSITION_TOLERANCE:
            left_motor.setVelocity(0.0)
            right_motor.setVelocity(0.0)
            return

        target_heading = math.atan2(dy, dx)
        heading = get_heading(robot_node)
        diff = angle_diff(target_heading, heading)

        if abs(diff) > ANGLE_TOLERANCE:
            turn = TURN_SPEED if diff > 0 else -TURN_SPEED
            left_motor.setVelocity(-turn)
            right_motor.setVelocity(turn)
        else:
            correction = max(-1.0, min(1.0, diff * 4.0))
            left_motor.setVelocity(min(MAX_SPEED, FORWARD_SPEED * (1 - correction * 0.5)))
            right_motor.setVelocity(min(MAX_SPEED, FORWARD_SPEED * (1 + correction * 0.5)))


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main():
    supervisor = Supervisor()
    timestep = int(supervisor.getBasicTimeStep())

    robot_node = supervisor.getFromDef("robot")
    if robot_node is None:
        print('[maze_solver] ERROR: no node with DEF "robot" found in the world.', file=sys.stderr)
        return

    left_motor = supervisor.getDevice("left wheel motor")
    right_motor = supervisor.getDevice("right wheel motor")
    left_motor.setPosition(float("inf"))   # velocity control mode
    right_motor.setPosition(float("inf"))
    left_motor.setVelocity(0.0)
    right_motor.setVelocity(0.0)

    gps = supervisor.getDevice("gps")
    gps.enable(timestep)

    supervisor.step(timestep)
    # ---- 1) Generate a brand-new random maze --------------------------------
    random.seed()
    grid = generate_maze(MAZE_SIZE)
    print_maze(grid)

    # ---- 2) Spawn the maze walls into the running simulation -----------------
    wall_count = build_walls_in_world(supervisor, grid)
    print(f"[maze_solver] Spawned {wall_count} wall segments for a "
          f"{MAZE_SIZE}x{MAZE_SIZE} maze (cell size {CELL_SIZE} m).")

    # ---- 3) Solve it with A* --------------------------------------------------
    path = astar(grid, START_CELL, GOAL_CELL)
    if path is None:
        print("[maze_solver] ERROR: no path found (should not happen for a perfect maze).",
              file=sys.stderr)
        return

    print(f"[maze_solver] A* path found: {len(path)} cells, {len(path) - 1} steps.")
    print("[maze_solver] Path: " + " -> ".join(str(cell) for cell in path))

    # ---- 4) Drive the path, cell by cell --------------------------------------
    total_steps = len(path) - 1
    for step_index, cell in enumerate(path[1:], start=1):
        target = maze_to_world(cell)
        drive_to(supervisor, robot_node, gps, left_motor, right_motor, target, timestep)
        print(f"[maze_solver] Reached cell {cell} ({step_index}/{total_steps})")

    left_motor.setVelocity(0.0)
    right_motor.setVelocity(0.0)
    print("[maze_solver] Goal reached! Maze solved.")

    while supervisor.step(timestep) != -1:
        pass


if __name__ == "__main__":
    main()
