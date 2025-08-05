import heapq
import matplotlib.pyplot as plt
import matplotlib.animation as animation

def load_map(file_path):
    with open(file_path, 'r') as f:
        return [list(line.rstrip('\n')) for line in f.readlines()]

def find_charge_point(grid):
    charge_points = []
    for i, row in enumerate(grid):
        for j, cell in enumerate(row):
            if cell == '#':
                charge_points.append((i, j))
    if not charge_points:
        return None
    # Calculate the block center of all charge points
    min_x = min(p[0] for p in charge_points)
    min_y = min(p[1] for p in charge_points)
    return (min_x + 1, min_y + 1)  # Center of 2x2 block

def create_graph_from_blocks(grid):
    graph = {}
    rows = len(grid)
    cols = max(len(row) for row in grid)  # Account for irregular row lengths

    def valid_cell(x, y):
        return 0 <= x < rows and 0 <= y < len(grid[x]) and grid[x][y] in ['O', '#']

    def get_block(x, y):
        return (x // 2, y // 2)

    start = find_charge_point(grid)
    if not start:
        raise ValueError("Charging point '#' not found in the map.")

    start_block = get_block(*start)

    for i in range(0, rows, 2):
        for j in range(0, cols, 2):
            if valid_cell(i, j) or valid_cell(i + 1, j) or valid_cell(i, j + 1) or valid_cell(i + 1, j + 1):
                block = get_block(i, j)
                if block not in graph:
                    graph[block] = []

                # Connect to adjacent blocks
                for di, dj in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                    ni, nj = i + 2 * di, j + 2 * dj
                    if valid_cell(ni, nj) or valid_cell(ni + 1, nj) or valid_cell(ni, nj + 1) or valid_cell(ni + 1, nj + 1):
                        neighbor_block = get_block(ni, nj)
                        if neighbor_block not in graph:
                            graph[neighbor_block] = []
                        if neighbor_block not in graph[block]:
                            graph[block].append(neighbor_block)
                        if block not in graph[neighbor_block]:
                            graph[neighbor_block].append(block)

    return graph, start_block

def heuristic(current, goal, battery, charge_block):
    distance_to_goal = abs(current[0] - goal[0]) + abs(current[1] - goal[1])
    distance_to_charge = abs(current[0] - charge_block[0]) + abs(current[1] - charge_block[1])

    # Prioritize cleaning nearby cells more efficiently
    efficiency_bonus = -0.5 * (abs(goal[0] - charge_block[0]) + abs(goal[1] - charge_block[1]))

    # Strongly prioritize returning to charge if battery is below 50%
    if battery <= 25:
        return distance_to_charge * 10  # Heavily weight the distance to the charger

    return distance_to_goal + efficiency_bonus

def a_star_cleaning(graph, start):
    unvisited = set(graph.keys())
    visited = set()
    route = []
    directions = []
    current = start
    battery = 50

    direction_map = {
        (0, 1): 'RIGHT',
        (1, 0): 'DOWN',
        (0, -1): 'LEFT',
        (-1, 0): 'UP'
    }

    while unvisited:
        if battery <= 0:
            print("Battery depleted. Cannot continue cleaning.")
            break

        if current not in visited:
            visited.add(current)
            unvisited.discard(current)
            route.append(current)
            battery -= 1
            print(f"Cleaning block {current}. Battery level: {battery}")

        # Recharge if at charging point
        if current == start:
            battery = 50

        # If battery is low, go back to charging point
        if battery <= 25 and current != start:
            path_back = a_star(graph, current, start, battery, start)
            if path_back:
                for i in range(1, len(path_back)):
                    move = (path_back[i][0] - path_back[i - 1][0], path_back[i][1] - path_back[i - 1][1])
                    directions.append(direction_map[move])
                route.extend(path_back[1:])
                current = start
                continue

        # If no more unvisited cells, return to charging point
        if not unvisited:
            path_back = a_star(graph, current, start, battery, start)
            if path_back:
                for i in range(1, len(path_back)):
                    move = (path_back[i][0] - path_back[i - 1][0], path_back[i][1] - path_back[i - 1][1])
                    directions.append(direction_map[move])
                route.extend(path_back[1:])
            break

        # Find next target block
        closest = min(unvisited, key=lambda node: heuristic(current, node, battery, start))
        path = a_star(graph, current, closest, battery, start)
        if not path:
            print(f"Error: No path found from {current} to {closest}.")
            break

        for i in range(1, len(path)):
            move = (path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1])
            directions.append(direction_map[move])

        route.extend(path[1:])  # Append path excluding the starting node
        current = closest

    print(f"Cleaning completed. Final battery level: {battery}")

    # Verification of all blocks cleaned
    if unvisited:
        print("Warning: Not all blocks were cleaned.")
    else:
        print("All blocks cleaned successfully.")

    # Save directions to a file
    with open("route.txt", "w") as f:
        for direction in directions:
            f.write(direction + "\n")

    return route

def a_star(graph, start, goal, battery, charge_block):
    open_set = []
    heapq.heappush(open_set, (0, start))
    came_from = {}
    g_score = {start: 0}
    f_score = {start: heuristic(start, goal, battery, charge_block)}

    while open_set:
        _, current = heapq.heappop(open_set)

        if current == goal:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(start)
            path.reverse()
            return path

        for neighbor in graph.get(current, []):
            tentative_g_score = g_score[current] + 1

            if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g_score
                f_score[neighbor] = tentative_g_score + heuristic(neighbor, goal, battery, charge_block)
                heapq.heappush(open_set, (f_score[neighbor], neighbor))

    return []

def simulate_route(graph, charge_block, route):
    fig, ax = plt.subplots()

    # Draw the graph
    visited_blocks = set()

    for n, edges in graph.items():
        x, y = n
        ax.plot(y, -x, 'bo')  # Plot the node (invert y-axis for correct orientation)
        for edge in edges:
            ex, ey = edge
            ax.plot([y, ey], [-x, -ex], 'k-', alpha=0.3)  # Draw edges lightly

    # Highlight the charging point
    cx, cy = charge_block
    ax.plot(cy, -cx, 'ro', label="Charging Point")

    # Initialize cleaner position
    cleaner, = ax.plot([], [], 'go', markersize=10, label="Cleaner")

    def update(frame):
        node = route[frame]
        x, y = node
        cleaner.set_data([y], [-x])

        # Mark the block as visited
        if node not in visited_blocks and node != charge_block:
            visited_blocks.add(node)
            ax.plot(y, -x, 's', color='brown', markersize=10, alpha=0.5)  # Mark visited block

        return cleaner,

    ani = animation.FuncAnimation(fig, update, frames=len(route), interval=500, blit=True)

    ax.legend()
    ax.set_title("Simulation of Cleaning Route")
    ax.set_aspect('equal')  # Ensure the graph is square
    plt.show()

if __name__ == "__main__":
    map_file = "map.txt"
    grid = load_map(map_file)
    graph, charge_block = create_graph_from_blocks(grid)

    # Cleaning route using A*
    route = a_star_cleaning(graph, charge_block)
    if route:
        print(f"Cleaning route starting at {charge_block}: {route}")
    else:
        print("Error: No valid cleaning route could be generated.")

    # Simulate the cleaning route
    simulate_route(graph, charge_block, route)
