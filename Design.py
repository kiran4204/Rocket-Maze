

import os
import random
import sys
from collections import deque

SIZE = 13          # The maze is SIZE x SIZE cells.
POPULATION = 60    # Mazes in each generation.
GENERATIONS = 150
KEEP = 15          # The best mazes survive and become parents.
MUTATION = 0.02    # Chance that any one cell flips.
WALL_CHANCE = 0.3

# Symbols must be two columns wide. If emojis show as boxes, use "()" and "##".
PLAYER = "🚀"  # rocket
WALL = "🪨"    # rock
FINISH = "🏁"  # chequered flag

START = (0, 0)
EXIT = (SIZE - 1, SIZE - 1)
STEPS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def neighbours(maze, cell):
    """Return the open cells next to this one."""
    row, col = cell
    result = []
    for dr, dc in STEPS:
        r, c = row + dr, col + dc
        if 0 <= r < SIZE and 0 <= c < SIZE and not maze[r][c]:
            result.append((r, c))
    return result


def solve(maze):
    """Breadth-first search. Return the shortest path, or None if unsolvable."""
    came_from = {START: None}
    queue = deque([START])
    while queue:
        cell = queue.popleft()
        if cell == EXIT:
            path = []
            while cell is not None:
                path.append(cell)
                cell = came_from[cell]
            return path[::-1]
        for nxt in neighbours(maze, cell):
            if nxt not in came_from:
                came_from[nxt] = cell
                queue.append(nxt)
    return None


def measure(maze):
    """Return (steps to the exit, dead ends), or None if there is no way out."""
    path = solve(maze)
    if path is None:
        return None
    dead_ends = sum(
        1
        for r in range(SIZE)
        for c in range(SIZE)
        if not maze[r][c] and (r, c) not in (START, EXIT)
        and len(neighbours(maze, (r, c))) == 1
    )
    return len(path) - 1, dead_ends


def fitness(maze):
    """Higher means harder. Unsolvable mazes score lowest."""
    result = measure(maze)
    if result is None:
        return -1
    steps, dead_ends = result
    return steps + 2 * dead_ends


def clear_ends(maze):
    maze[START[0]][START[1]] = False
    maze[EXIT[0]][EXIT[1]] = False
    return maze


def random_maze():
    """True is a wall, False is open floor."""
    return clear_ends([[random.random() < WALL_CHANCE for _ in range(SIZE)]
                       for _ in range(SIZE)])


def breed(first, second):
    """Join the top of one parent to the bottom of another, then mutate."""
    cut = random.randint(1, SIZE - 1)
    child = [row[:] for row in first[:cut] + second[cut:]]
    for r in range(SIZE):
        for c in range(SIZE):
            if random.random() < MUTATION:
                child[r][c] = not child[r][c]
    return clear_ends(child)


def evolve():
    """Run the genetic algorithm and return the best maze."""
    population = [random_maze() for _ in range(POPULATION)]
    for _ in range(GENERATIONS):
        population.sort(key=fitness, reverse=True)
        parents = population[:KEEP]
        children = [breed(*random.sample(parents, 2))
                    for _ in range(POPULATION - KEEP)]
        population = parents + children
    return max(population, key=fitness)


def draw(maze, player=None, path=()):
    print("+" + "--" * SIZE + "+")
    for r in range(SIZE):
        line = ""
        for c in range(SIZE):
            if (r, c) == player:
                line += PLAYER
            elif (r, c) == START:
                line += "S "
            elif (r, c) == EXIT:
                line += FINISH
            elif maze[r][c]:
                line += WALL
            elif (r, c) in path:
                line += ". "
            else:
                line += "  "
        print("|" + line + "|")
    print("+" + "--" * SIZE + "+")


def clear_screen():
    print("\033[2J\033[H", end="")


def banner():
    print("=" * 36)
    print(f"   {PLAYER}  AUTO LEVEL DESIGNER  {FINISH}")
    print("=" * 36)
    print(f"Guide {PLAYER} to {FINISH} and avoid the rocks {WALL}")
    print("w = up, a = left, s = down, d = right")
    print("Type several letters at once if you like. q = quit.\n")


def stars(count, best):
    """Three stars for the shortest route, two if close, otherwise one."""
    if count == best:
        return 3
    return 2 if count <= best * 1.5 else 1


def play(maze):
    """Let the player walk through the maze with W, A, S and D."""
    moves = {"w": (-1, 0), "s": (1, 0), "a": (0, -1), "d": (0, 1)}
    player, count, message = START, 0, ""
    best = len(solve(maze)) - 1
    while player != EXIT:
        clear_screen()
        banner()
        draw(maze, player)
        print(f"Moves: {count}")
        if message:
            print(message)
        message = ""
        answer = input("Move: ").strip().lower()
        if answer == "q":
            print("You left the level.")
            return
        for key in answer:
            if key not in moves:
                message = "Use only w, a, s, d or q."
                break
            nxt = (player[0] + moves[key][0], player[1] + moves[key][1])
            if nxt not in neighbours(maze, player):
                message = "\U0001F4A5 Crashed! Blocked!"
                break
            player, count = nxt, count + 1
            if player == EXIT:
                break
    clear_screen()
    draw(maze, player)
    print("\U0001F389 You reached the finish! \U0001F389")
    print(f"Moves: {count} | Shortest route: {best}")
    print("Rating: " + "\u2B50" * stars(count, best))


def ask_yes(question):
    return input(question + " (y/n) ").strip().lower() == "y"


def main():
    os.system("")  # Turns on screen clearing in the Windows terminal.
    # Lets older Windows setups print emojis without crashing.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        while True:
            clear_screen()
            banner()
            print("Building your level...")
            maze = evolve()
            play(maze)
            if ask_yes("Show the solution?"):
                draw(maze, path=set(solve(maze)))
            if not ask_yes("Play a new level?"):
                break
    except (KeyboardInterrupt, EOFError):
        print()
    print("Thanks for playing!")


if __name__ == "__main__":
    main()
