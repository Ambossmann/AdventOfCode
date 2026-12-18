import time
from collections import deque
from datetime import timedelta
from enum import Enum
from functools import cache
from itertools import combinations
from pathlib import Path
from typing import Callable

from frozendict import frozendict

__location__ = Path(__file__).parent.resolve()
input_file = __location__ / "input.txt"


class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    @cache
    def add(self, pos: tuple[int, int]) -> tuple[int, int]:
        return (pos[0] + self.value[0], pos[1] + self.value[1])

    def mirror(self):
        match self:
            case Direction.UP:
                return Direction.DOWN
            case Direction.DOWN:
                return Direction.UP
            case Direction.LEFT:
                return Direction.RIGHT
            case Direction.RIGHT:
                return Direction.LEFT


def in_grid_curry(grid: list[list[str]]) -> Callable[[int, int], bool]:
    width = len(grid[0])
    height: int = len(grid)

    def in_grid(x: int, y: int) -> bool:
        return 0 <= y < height and 0 <= x < width

    return in_grid


in_grid: Callable[[int, int], bool]


def possible_and_definitive_inputs(
    grid: list[list[str]], pos: tuple[int, int]
) -> tuple[set[Direction], set[Direction]]:
    possible_input = set[Direction]()
    definitive_input = set[Direction]()

    up_x, up_y = Direction.UP.add(pos)
    if in_grid(up_x, up_y):
        match grid[up_y][up_x]:
            case ".":
                possible_input.add(Direction.UP)
            case "|" | "F" | "7":
                possible_input.add(Direction.UP)
                definitive_input.add(Direction.UP)
            case "#" | "-" | "L" | "J":
                pass
            case _:
                raise RuntimeError

    down_x, down_y = Direction.DOWN.add(pos)
    if in_grid(down_x, down_y):
        match grid[down_y][down_x]:
            case ".":
                possible_input.add(Direction.DOWN)
            case "|" | "L" | "J":
                possible_input.add(Direction.DOWN)
                definitive_input.add(Direction.DOWN)
            case "#" | "-" | "F" | "7":
                pass
            case _:
                raise RuntimeError

    left_x, left_y = Direction.LEFT.add(pos)
    if in_grid(left_x, left_y):
        match grid[left_y][left_x]:
            case ".":
                possible_input.add(Direction.LEFT)
            case "-" | "F" | "L":
                possible_input.add(Direction.LEFT)
                definitive_input.add(Direction.LEFT)
            case "#" | "|" | "7" | "J":
                pass
            case _:
                raise RuntimeError

    right_x, right_y = Direction.RIGHT.add(pos)
    if in_grid(right_x, right_y):
        match grid[right_y][right_x]:
            case ".":
                possible_input.add(Direction.RIGHT)
            case "-" | "7" | "J":
                possible_input.add(Direction.RIGHT)
                definitive_input.add(Direction.RIGHT)
            case "#" | "|" | "F" | "L":
                pass
            case _:
                raise RuntimeError

    return possible_input, definitive_input


def circuit_from_input_dirs(input_dirs: set[Direction]):
    if Direction.UP in input_dirs:
        if Direction.DOWN in input_dirs:
            circuit = "|"
        elif Direction.LEFT in input_dirs:
            circuit = "J"
        elif Direction.RIGHT in input_dirs:
            circuit = "L"
        else:
            raise RuntimeError
    elif Direction.DOWN in input_dirs:
        if Direction.LEFT in input_dirs:
            circuit = "7"
        elif Direction.RIGHT in input_dirs:
            circuit = "F"
        else:
            raise RuntimeError
    elif Direction.LEFT in input_dirs and Direction.RIGHT in input_dirs:
        circuit = "-"
    else:
        raise RuntimeError
    return circuit


def all_positions(
    grid: list[list[str]],
) -> list[tuple[int, int]]:
    return [(x, y) for y in range(len(grid)) for x in range(len(grid[y]))]


def reachable_from_top_left(grid: list[list[str]]):

    width = len(grid[0])
    height: int = len(grid)

    workset = deque[tuple[int, int]]()
    workset.append((0, 0))

    reachable = [[False for _ in range(len(grid[0]))] for _ in range(len(grid))]
    reachable[0][0] = True
    counter = 1

    while workset:
        x, y = workset.popleft()

        # Up
        n_x = x
        n_y = y - 1
        if 0 <= n_y:
            if grid[n_y][n_x] in ".|F7":
                if not reachable[n_y][n_x]:
                    reachable[n_y][n_x] = True
                    workset.append((n_x, n_y))

        # Down
        n_x = x
        n_y = y + 1
        if n_y < height:
            if grid[n_y][n_x] in ".|LJ":
                if not reachable[n_y][n_x]:
                    reachable[n_y][n_x] = True
                    workset.append((n_x, n_y))

        # Left
        n_x = x - 1
        n_y = y
        if 0 <= n_x:
            if grid[n_y][n_x] in ".-FL":
                if not reachable[n_y][n_x]:
                    reachable[n_y][n_x] = True
                    workset.append((n_x, n_y))

        # Right
        n_x = x + 1
        n_y = y
        if n_x < width:
            if grid[n_y][n_x] in ".-7J":
                if not reachable[n_y][n_x]:
                    reachable[n_y][n_x] = True
                    workset.append((n_x, n_y))

        counter += 1

    return counter


def partition_grid(grid: list[list[str]]):

    width = len(grid[0])
    height: int = len(grid)

    unused_tiles = set(all_positions(grid))
    partitions = [[0 for _ in range(len(grid[0]))] for _ in range(len(grid))]
    partition = 0

    workset = deque[tuple[int, int]]()

    while unused_tiles:
        t_x, t_y = tile = unused_tiles.pop()

        if grid[t_y][t_x] in ".#":
            continue

        current_partition = (partition := partition + 1)

        workset.append(tile)
        visited = {tile}

        while workset:
            x, y = workset.popleft()
            partitions[y][x] = current_partition

            # Up
            n_x = x
            n_y = y - 1
            if 0 <= n_y:
                if grid[n_y][n_x] in "|F7":
                    neighbor = (n_x, n_y)
                    if neighbor not in visited:
                        visited.add(neighbor)
                        workset.append(neighbor)
                        unused_tiles.remove(neighbor)

            # Down
            n_x = x
            n_y = y + 1
            if n_y < height:
                if grid[n_y][n_x] in "|LJ":
                    neighbor = (n_x, n_y)
                    if neighbor not in visited:
                        visited.add(neighbor)
                        workset.append(neighbor)
                        unused_tiles.remove(neighbor)

            # Left
            n_x = x - 1
            n_y = y
            if 0 <= n_x:
                if grid[n_y][n_x] in "-FL":
                    neighbor = (n_x, n_y)
                    if neighbor not in visited:
                        visited.add(neighbor)
                        workset.append(neighbor)
                        unused_tiles.remove(neighbor)

            # Right
            n_x = x + 1
            n_y = y
            if n_x < width:
                if grid[n_y][n_x] in "-7J":
                    neighbor = (n_x, n_y)
                    if neighbor not in visited:
                        visited.add(neighbor)
                        workset.append(neighbor)
                        unused_tiles.remove(neighbor)

    return partitions, partition


def deduce_obvious(grid: list[list[str]]) -> None:
    workset = set[tuple[int, int]]()
    for y in range(len(grid)):
        for x in range(len(grid[y])):
            workset.add((x, y))

    while workset:
        x, y = pos = workset.pop()

        if grid[y][x] != ".":
            continue

        possible_input, definitive_input = possible_and_definitive_inputs(grid, pos)

        assert len(possible_input) >= 2
        assert len(definitive_input) <= 2

        if len(definitive_input) == 2:
            input_dirs = definitive_input
        elif len(possible_input) == 2:
            input_dirs = possible_input
        else:
            continue

        grid[y][x] = circuit_from_input_dirs(input_dirs)

        for d in Direction:
            updated_x, updated_y = updated_pos = d.add(pos)
            if in_grid(updated_x, updated_y):
                workset.add(updated_pos)


def get_holes(grid: list[list[str]]) -> list[list[tuple[int, int]]]:
    holes: list[list[tuple[int, int]]] = []

    for y in range(len(grid)):
        for x in range(len(grid[y])):
            if grid[y][x] != ".":
                continue

            pos = (x, y)
            if any(pos in hole for hole in holes):
                continue

            hole = [pos]
            holes.append(hole)

            workset = deque[tuple[int, int]]()
            workset.append(pos)

            while workset:
                pos = workset.popleft()

                for d in Direction:
                    updated_x, updated_y = updated_pos = d.add(pos)
                    if not in_grid(updated_x, updated_y):
                        continue

                    if grid[updated_y][updated_x] != ".":
                        continue

                    if updated_pos in hole:
                        continue

                    workset.append(updated_pos)
                    hole.append(updated_pos)

    return holes


def possible_hole_fills(
    grid: list[list[str]],
    partitions: list[list[int]],
    positions: list[tuple[int, int]],
    index: int,
    unusable: int,
) -> list[tuple[frozenset[tuple[int, int]], frozendict[tuple[int, int], str]]]:

    if index >= len(positions):
        reachable = reachable_from_top_left(grid)

        if reachable < len(grid) * len(grid[0]) - unusable:
            return []

        # return {frozendict[tuple[int, int], str]((p, grid[p[1]][p[0]]) for p in positions)}

        width = len(grid[0])
        height: int = len(grid)

        connections = set[tuple[int, int]]()

        workset = deque[tuple[int, int]]()
        unused_tiles = set(positions)
        while unused_tiles:
            t_x, t_y = tile = unused_tiles.pop()

            if grid[t_y][t_x] in ".#":
                raise RuntimeError

            ends: list[tuple[int, int]] = []

            workset.append(tile)
            visited = {tile}

            while workset:
                x, y = workset.popleft()

                # Up
                n_x = x
                n_y = y - 1
                if 0 <= n_y:
                    if grid[n_y][n_x] in "|F7":
                        neighbor = (n_x, n_y)
                        if neighbor not in visited:
                            visited.add(neighbor)
                            if neighbor not in positions:
                                ends.append(neighbor)
                            else:
                                workset.append(neighbor)
                                unused_tiles.remove(neighbor)

                # Down
                n_x = x
                n_y = y + 1
                if n_y < height:
                    if grid[n_y][n_x] in "|LJ":
                        neighbor = (n_x, n_y)
                        if neighbor not in visited:
                            visited.add(neighbor)
                            if neighbor not in positions:
                                ends.append(neighbor)
                            else:
                                workset.append(neighbor)
                                unused_tiles.remove(neighbor)

                # Left
                n_x = x - 1
                n_y = y
                if 0 <= n_x:
                    if grid[n_y][n_x] in "-FL":
                        neighbor = (n_x, n_y)
                        if neighbor not in visited:
                            visited.add(neighbor)
                            if neighbor not in positions:
                                ends.append(neighbor)
                            else:
                                workset.append(neighbor)
                                unused_tiles.remove(neighbor)

                # Right
                n_x = x + 1
                n_y = y
                if n_x < width:
                    if grid[n_y][n_x] in "-7J":
                        neighbor = (n_x, n_y)
                        if neighbor not in visited:
                            visited.add(neighbor)
                            if neighbor not in positions:
                                ends.append(neighbor)
                            else:
                                workset.append(neighbor)
                                unused_tiles.remove(neighbor)

            if len(ends) != 2:
                return []

            connections.add(tuple(sorted(map(lambda x: partitions[x[1]][x[0]], ends))))  # pyright: ignore[reportArgumentType]

        return [
            (
                frozenset(connections),
                frozendict[tuple[int, int], str]((p, grid[p[1]][p[0]]) for p in positions),
            )
        ]

    x, y = pos = positions[index]

    possible_input, definitive_input = possible_and_definitive_inputs(grid, pos)

    if len(possible_input) < 2:
        return []

    if len(definitive_input) > 2:
        return []

    if len(definitive_input) == 2:
        input_dirs = [definitive_input]
    elif len(definitive_input) == 1:
        definitive = next(iter(definitive_input))
        input_dirs = [{definitive, possible} for possible in (possible_input - definitive_input)]
    else:
        input_dirs = [set(p) for p in combinations(possible_input, 2)]

    possible_fills = list[tuple[frozenset[tuple[int, int]], frozendict[tuple[int, int], str]]]()
    for input_dir in input_dirs:
        grid[y][x] = circuit_from_input_dirs(input_dir)
        print(f"{index:02}/{len(positions):02}", end="\r", flush=True)

        possible_fills.extend(possible_hole_fills(grid, partitions, positions, index + 1, unusable))

        grid[y][x] = "."

    return possible_fills


def try_hole_configs(
    grid: list[list[str]],
    hole_configs: list[list[tuple[frozenset[tuple[int, int]], frozendict[tuple[int, int], str]]]],
    partition_count: int,
    connections: frozenset[tuple[int, int]],
    index: int,
) -> bool:
    if index >= len(hole_configs):
        connections_dict: dict[int, list[int]] = {i: [] for i in range(1, partition_count + 1)}
        for c1, c2 in connections:
            connections_dict[c1].append(c2)
            connections_dict[c2].append(c1)

        reachable = set([1])
        workset = deque([1])

        while workset:
            part = workset.popleft()

            for neighbor in connections_dict[part]:
                if neighbor not in reachable:
                    reachable.add(neighbor)
                    workset.append(neighbor)

        for i in range(1, partition_count + 1):
            if i not in reachable:
                return False

        return len(reachable) == partition_count

    print(f"{index:03}/{len(hole_configs):03}", end="\r", flush=True)
    for config in hole_configs[index]:
        cons, circuits = config

        for (x, y), circuit in circuits.items():
            grid[y][x] = circuit

        if try_hole_configs(
            grid, hole_configs, partition_count, connections.union(cons), index + 1
        ):
            return True

    return False


def calculate_cost(grid: list[list[str]]) -> int:
    cost = 0
    for y in range(len(grid)):
        for x in range(len(grid[y])):
            match grid[y][x]:
                case "|":
                    circuit_cost = 2
                case "-":
                    circuit_cost = 3
                case "F":
                    circuit_cost = 5
                case "7":
                    circuit_cost = 7
                case "L":
                    circuit_cost = 11
                case "J":
                    circuit_cost = 13
                case _:
                    continue

            cost += (1 + y + 1000 * x) * circuit_cost
    return cost


def task1() -> int:
    grid = load_input()
    deduce_obvious(grid)
    return calculate_cost(grid)


def task2() -> int:
    grid = load_input()
    deduce_obvious(grid)

    partitions, partition_count = partition_grid(grid)
    # print(partition_count)
    # print("\n".join(map(lambda x: "".join(map(lambda i: f"{i:x}", x)), partitions)))
    # print("\n".join(map("".join, grid)))

    holes = get_holes(grid)
    unusable = len(list(filter(lambda x: grid[x[1]][x[0]] == "#", all_positions(grid))))

    hole_configs = list(map(lambda x: possible_hole_fills(grid, partitions, x, 0, unusable), holes))
    # print(hole_configs)
    # print([len(c) for c in hole_configs])
    # print(math.prod([len(c) for c in hole_configs]))
    # print("\n".join(map("".join, grid)))

    print(" " * 20, end="\r", flush=True)

    if not try_hole_configs(grid, hole_configs, partition_count, frozenset(), 0):
        raise RuntimeError
    return calculate_cost(grid)


def load_input():
    with open(input_file, encoding="utf-8") as inp:
        grid = list(map(lambda x: list(x.strip()), inp.readlines()))
        global in_grid
        in_grid = in_grid_curry(grid)
        return grid


def main():
    start = time.perf_counter()
    task1_output = task1()
    end = time.perf_counter()
    print(f"Task 1: Result: {task1_output} Execution time: {timedelta(seconds=end - start)}")

    start = time.perf_counter()
    task2_output = task2()
    end = time.perf_counter()
    print(f"Task 2: Result: {task2_output} Execution time: {timedelta(seconds=end - start)}")


if __name__ == "__main__":
    main()
