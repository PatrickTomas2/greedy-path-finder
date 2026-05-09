# ============================================================
#  GREEDY ALGORITHM — Dijkstra's Shortest Path
#  Topic: Apply Greedy Algorithms in Programming (Python)
#
#  GREEDY STRATEGY:
#  At every step, greedily pick the UNVISITED node with
#  the SMALLEST known distance and finalize it.
# ============================================================

import heapq

def dijkstra(graph, start):
    distances = {node: float('inf') for node in graph}
    distances[start] = 0
    priority_queue = [(0, start)]
    visited = set()

    while priority_queue:
        # GREEDY CHOICE: always process the closest unvisited node
        current_dist, current_node = heapq.heappop(priority_queue)
        if current_node in visited:
            continue
        visited.add(current_node)

        for neighbor, weight in graph[current_node]:
            distance = current_dist + weight
            if distance < distances[neighbor]:   # Found a shorter path
                distances[neighbor] = distance
                heapq.heappush(priority_queue, (distance, neighbor))

    return distances

if __name__ == "__main__":
    graph = {
        'A': [('B', 1), ('C', 4)],
        'B': [('A', 1), ('C', 2), ('D', 5)],
        'C': [('A', 4), ('B', 2), ('D', 1)],
        'D': [('B', 5), ('C', 1)],
    }
    result = dijkstra(graph, 'A')
    print("Shortest distances from node 'A':")
    for node, dist in sorted(result.items()):
        print(f"  A -> {node} : {dist}")

# OUTPUT:
# Shortest distances from node 'A':
#   A -> A : 0
#   A -> B : 1
#   A -> C : 3
#   A -> D : 4
