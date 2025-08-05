import heapq
import matplotlib.pyplot as plt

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

def save_graph(file_path, graph, charge_block):
    with open(file_path, 'w') as f:
        f.write(f"Charging block: {charge_block}\n")
        for node, edges in graph.items():
            f.write(f"{node}: {', '.join(map(str, edges))}\n")

def visualize_graph(graph, charge_block):
    fig, ax = plt.subplots()
    for node, edges in graph.items():
        x, y = node
        ax.plot(y, -x, 'bo')  # Plot the node (invert y-axis for correct orientation)
        for edge in edges:
            ex, ey = edge
            ax.plot([y, ey], [-x, -ex], 'k-')  # Draw edges
    cx, cy = charge_block
    ax.plot(cy, -cx, 'ro', label="Charge Point")  # Highlight charge point
    ax.legend()
    ax.set_title("Graph Visualization")
    ax.set_aspect('equal')  # Ensure the graph is square
    plt.show()

if __name__ == "__main__":
    map_file = "map.txt"
    output_file = "graph.txt"
    grid = load_map(map_file)
    graph, charge_block = create_graph_from_blocks(grid)
    save_graph(output_file, graph, charge_block)
    visualize_graph(graph, charge_block)
    print(f"Graph saved to {output_file}")
