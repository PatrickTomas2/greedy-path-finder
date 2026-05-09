# ============================================================
#  GREEDY PATH — Pygame Dijkstra's Algorithm Visualizer
#  Topic: Apply Greedy Algorithms in Programming (Python)
#
#  REQUIREMENTS:
#    pip install pygame
#
#  HOW TO PLAY:
#    - Left-click  : Draw walls
#    - Right-click : Erase walls
#    - SPACE       : Run Dijkstra's algorithm (animated)
#    - R           : Reset the grid
#    - S           : Set Start node (then click a cell)
#    - E           : Set End node   (then click a cell)
# ============================================================

import pygame
import heapq
import sys
import time
import random

# ── Constants ────────────────────────────────────────────
ROWS, COLS  = 25, 40         # Grid dimensions
CELL_SIZE   = 28             # Pixels per cell
PANEL_H     = 90             # Bottom info panel height

WIN_W = COLS * CELL_SIZE
WIN_H = ROWS * CELL_SIZE + PANEL_H

FPS           = 60
ANIM_DELAY    = 0.012        # Seconds between each Dijkstra step (visual speed)

# ── Colors ───────────────────────────────────────────────
BG          = (13,  17,  23)
GRID_LINE   = (30,  36,  43)
CLR_EMPTY   = (22,  27,  34)
CLR_WALL    = (45,  51,  59)
CLR_START   = (14,  94,  48)   # green
CLR_END     = (122, 26,  26)   # red
CLR_VISITED = (26,  58,  92)   # blue
CLR_PATH    = (58,  48,   0)   # dark gold bg
CLR_PATH_DOT= (227, 179, 65)   # gold dot
CLR_FRONTIER= (36,  82, 130)   # lighter blue for current frontier
CLR_TEXT    = (230, 237, 243)
CLR_MUTED   = (139, 148, 158)
CLR_ACCENT  = (88,  166, 255)
CLR_GREEN   = (63,  185,  80)
CLR_RED     = (255, 123, 114)
CLR_PANEL   = (13,  17,  23)

# ── Cell states ──────────────────────────────────────────
EMPTY    = 0
WALL     = 1
START    = 2
END      = 3
VISITED  = 4
PATH     = 5
FRONTIER = 6


def _random_end(rows, cols, start):
    """Return a random cell that is not the start cell."""
    while True:
        r = random.randint(0, rows - 1)
        c = random.randint(0, cols - 1)
        if (r, c) != start:
            return (r, c)


class Grid:
    def __init__(self, rows, cols):
        self.rows  = rows
        self.cols  = cols
        self.cells = [[EMPTY] * cols for _ in range(rows)]
        self.start = (rows // 2, 2)
        self.end   = _random_end(rows, cols, self.start)
        self.cells[self.start[0]][self.start[1]] = START
        self.cells[self.end[0]][self.end[1]]     = END

    def reset_path(self):
        """Clear only visited/path/frontier cells, keep walls, start, end."""
        for r in range(self.rows):
            for c in range(self.cols):
                if self.cells[r][c] in (VISITED, PATH, FRONTIER):
                    self.cells[r][c] = EMPTY

    def full_reset(self):
        self.cells = [[EMPTY] * self.cols for _ in range(self.rows)]
        self.end   = _random_end(self.rows, self.cols, self.start)
        self.cells[self.start[0]][self.start[1]] = START
        self.cells[self.end[0]][self.end[1]]     = END

    def set_wall(self, r, c, val):
        if (r, c) not in (self.start, self.end):
            self.cells[r][c] = WALL if val else EMPTY

    def draw(self, surface, font_small):
        for r in range(self.rows):
            for c in range(self.cols):
                x  = c * CELL_SIZE
                y  = r * CELL_SIZE
                st = self.cells[r][c]

                # Background fill
                color = {
                    EMPTY:    CLR_EMPTY,
                    WALL:     CLR_WALL,
                    START:    CLR_START,
                    END:      CLR_END,
                    VISITED:  CLR_VISITED,
                    FRONTIER: CLR_FRONTIER,
                    PATH:     CLR_PATH,
                }.get(st, CLR_EMPTY)

                pygame.draw.rect(surface, color, (x, y, CELL_SIZE, CELL_SIZE))

                # Path dot
                if st == PATH:
                    cx = x + CELL_SIZE // 2
                    cy = y + CELL_SIZE // 2
                    pygame.draw.circle(surface, CLR_PATH_DOT, (cx, cy), 6)

                # Visited dot
                if st == VISITED:
                    cx = x + CELL_SIZE // 2
                    cy = y + CELL_SIZE // 2
                    pygame.draw.circle(surface, (58, 120, 195), (cx, cy), 5)

                # Start / End labels
                if st == START:
                    lbl = font_small.render("S", True, (200, 255, 200))
                    surface.blit(lbl, (x + CELL_SIZE//2 - lbl.get_width()//2,
                                       y + CELL_SIZE//2 - lbl.get_height()//2))
                if st == END:
                    lbl = font_small.render("E", True, (255, 200, 200))
                    surface.blit(lbl, (x + CELL_SIZE//2 - lbl.get_width()//2,
                                       y + CELL_SIZE//2 - lbl.get_height()//2))

                # Grid line
                pygame.draw.rect(surface, GRID_LINE, (x, y, CELL_SIZE, CELL_SIZE), 1)


def dijkstra_steps(grid):
    """
    GREEDY ALGORITHM — Dijkstra's Shortest Path
    Uses a min-heap. At every step, greedily picks the
    cell with the smallest known distance.

    Yields each visited cell one at a time for animation.
    Returns the path (list of cells) at the end.
    """
    start = grid.start
    end   = grid.end
    rows, cols = grid.rows, grid.cols

    dist     = {(r, c): float('inf') for r in range(rows) for c in range(cols)}
    prev     = {}
    dist[start] = 0

    # Min-heap: (distance, row, col)
    heap = [(0, start[0], start[1])]
    visited_set = set()

    while heap:
        # ── GREEDY CHOICE: always expand the closest unvisited cell ──
        d, r, c = heapq.heappop(heap)

        if (r, c) in visited_set:
            continue
        visited_set.add((r, c))

        # Yield for animation (mark as frontier first, then visited)
        if (r, c) != start and (r, c) != end:
            yield ("visit", r, c)

        if (r, c) == end:
            break

        # Explore 4-directional neighbors (no diagonals)
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                if grid.cells[nr][nc] == WALL:
                    continue
                if (nr, nc) in visited_set:
                    continue
                new_dist = d + 1
                if new_dist < dist[(nr, nc)]:
                    dist[(nr, nc)]  = new_dist
                    prev[(nr, nc)]  = (r, c)
                    heapq.heappush(heap, (new_dist, nr, nc))

    # Reconstruct path
    path = []
    node = end
    while node in prev:
        path.append(node)
        node = prev[node]
    path.reverse()

    yield ("done", path)


def draw_panel(surface, font, font_small, state, nodes_visited, path_len, mode):
    y0 = ROWS * CELL_SIZE
    pygame.draw.rect(surface, CLR_PANEL, (0, y0, WIN_W, PANEL_H))
    pygame.draw.line(surface, GRID_LINE, (0, y0), (WIN_W, y0), 2)

    # Title
    title = font.render("GREEDY PATH — Dijkstra's Visualizer", True, CLR_ACCENT)
    surface.blit(title, (14, y0 + 8))

    # State message
    msgs = {
        "idle":      ("Draw walls (L-click). Press SPACE to find shortest path.", CLR_MUTED),
        "setting_s": ("Click a cell to SET the START node.",                       CLR_GREEN),
        "setting_e": ("Click a cell to SET the END node.",                         CLR_RED),
        "running":   ("Running Dijkstra's algorithm... (greedy: always pick closest node)", CLR_ACCENT),
        "done_path": (f"Path found!  Nodes visited: {nodes_visited}   Path length: {path_len}", CLR_GREEN),
        "no_path":   ("No path found! The end is unreachable.",                     CLR_RED),
    }
    msg, col = msgs.get(state, ("", CLR_MUTED))
    lbl = font_small.render(msg, True, col)
    surface.blit(lbl, (14, y0 + 34))

    # Controls
    controls = "[SPACE] Run   [R] Reset   [S] Set Start   [E] Set End   [L-click] Wall   [R-click] Erase"
    ctrl_lbl = font_small.render(controls, True, CLR_MUTED)
    surface.blit(ctrl_lbl, (14, y0 + 58))

    # Stat badges (right side)
    if state in ("done_path", "no_path", "running") and nodes_visited > 0:
        bx = WIN_W - 220
        by = y0 + 14

        pygame.draw.rect(surface, CLR_VISITED, (bx, by, 90, 28), border_radius=4)
        v_lbl = font_small.render(f"Visited: {nodes_visited}", True, CLR_TEXT)
        surface.blit(v_lbl, (bx + 6, by + 6))

        if path_len > 0:
            pygame.draw.rect(surface, (58, 48, 0), (bx + 100, by, 90, 28), border_radius=4)
            p_lbl = font_small.render(f"Path: {path_len}", True, CLR_PATH_DOT)
            surface.blit(p_lbl, (bx + 106, by + 6))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("GREEDY PATH — Dijkstra's Algorithm Visualizer")
    clock  = pygame.time.Clock()

    try:
        font       = pygame.font.SysFont("Consolas", 14, bold=True)
        font_small = pygame.font.SysFont("Consolas", 12)
        font_cell  = pygame.font.SysFont("Consolas", 14, bold=True)
    except:
        font       = pygame.font.SysFont(None, 16, bold=True)
        font_small = pygame.font.SysFont(None, 14)
        font_cell  = pygame.font.SysFont(None, 16, bold=True)

    grid          = Grid(ROWS, COLS)
    state         = "idle"   # idle | setting_s | setting_e | running | done_path | no_path
    drawing_wall  = None     # True=draw, False=erase
    nodes_visited = 0
    path_len      = 0
    mode          = "normal"

    # Animation generator
    dijkstra_gen  = None
    last_step_t   = 0

    running = True
    while running:

        # ── Event handling ────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    grid.full_reset()
                    state         = "idle"
                    nodes_visited = 0
                    path_len      = 0
                    dijkstra_gen  = None

                elif event.key == pygame.K_SPACE and state == "idle":
                    grid.reset_path()
                    nodes_visited = 0
                    path_len      = 0
                    dijkstra_gen  = dijkstra_steps(grid)
                    state         = "running"

                elif event.key == pygame.K_s and state == "idle":
                    state = "setting_s"

                elif event.key == pygame.K_e and state == "idle":
                    state = "setting_e"

            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                c = mx // CELL_SIZE
                r = my // CELL_SIZE
                if 0 <= r < ROWS and 0 <= c < COLS:
                    if state == "setting_s":
                        old_r, old_c = grid.start
                        grid.cells[old_r][old_c] = EMPTY
                        grid.start = (r, c)
                        grid.cells[r][c] = START
                        state = "idle"
                    elif state == "setting_e":
                        old_r, old_c = grid.end
                        grid.cells[old_r][old_c] = EMPTY
                        grid.end = (r, c)
                        grid.cells[r][c] = END
                        state = "idle"
                    elif state == "idle":
                        if event.button == 1:
                            drawing_wall = True
                            grid.set_wall(r, c, True)
                        elif event.button == 3:
                            drawing_wall = False
                            grid.set_wall(r, c, False)

            if event.type == pygame.MOUSEBUTTONUP:
                drawing_wall = None

            if event.type == pygame.MOUSEMOTION and drawing_wall is not None and state == "idle":
                mx, my = event.pos
                c = mx // CELL_SIZE
                r = my // CELL_SIZE
                if 0 <= r < ROWS and 0 <= c < COLS:
                    grid.set_wall(r, c, drawing_wall)

        # ── Dijkstra animation step ───────────────────────
        if state == "running" and dijkstra_gen is not None:
            now = time.time()
            if now - last_step_t >= ANIM_DELAY:
                last_step_t = now
                try:
                    result = next(dijkstra_gen)
                    if result[0] == "visit":
                        _, r, c = result
                        grid.cells[r][c] = VISITED
                        nodes_visited += 1
                    elif result[0] == "done":
                        path = result[1]
                        if path:
                            for (r, c) in path:
                                if (r, c) != grid.start and (r, c) != grid.end:
                                    grid.cells[r][c] = PATH
                            path_len = len(path) + 1
                            state = "done_path"
                        else:
                            state = "no_path"
                        dijkstra_gen = None
                except StopIteration:
                    state = "no_path"
                    dijkstra_gen = None

        # ── Draw ─────────────────────────────────────────
        screen.fill(BG)
        grid.draw(screen, font_cell)
        draw_panel(screen, font, font_small, state, nodes_visited, path_len, mode)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
