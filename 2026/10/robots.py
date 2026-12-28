import time
from collections import deque
from datetime import timedelta
from heapq import heappop, heappush
from pathlib import Path
from typing import Callable, Hashable

__location__ = Path(__file__).parent.resolve()
input_file = __location__ / "input.txt"


def square_to_transitions(square: str, square_size: int) -> dict[int, list[int]]:
    dfa: dict[int, list[int]] = {}

    start = square_size + 1

    workset = deque[int]([start])

    reachable = [False for _ in range(square_size * square_size)]
    reachable[start] = True

    while workset:
        pos = workset.popleft()

        dfa[pos] = []

        # Up
        neighbor = pos - square_size
        if square[neighbor] == "#":
            dfa[pos].append(pos)
        else:
            dfa[pos].append(neighbor)
            if not reachable[neighbor]:
                reachable[neighbor] = True
                workset.append(neighbor)

        # Down
        neighbor = pos + square_size
        if square[neighbor] == "#":
            dfa[pos].append(pos)
        else:
            dfa[pos].append(neighbor)
            if not reachable[neighbor]:
                reachable[neighbor] = True
                workset.append(neighbor)

        # Left
        neighbor = pos - 1
        if square[neighbor] == "#":
            dfa[pos].append(pos)
        else:
            dfa[pos].append(neighbor)
            if not reachable[neighbor]:
                reachable[neighbor] = True
                workset.append(neighbor)

        # Right
        neighbor = pos + 1
        if square[neighbor] == "#":
            dfa[pos].append(pos)
        else:
            dfa[pos].append(neighbor)
            if not reachable[neighbor]:
                reachable[neighbor] = True
                workset.append(neighbor)

    return dfa


def square_to_distance_map(square: str, square_size: int):
    finish = (square_size - 1) * square_size - 2

    workset = deque[int]([finish])

    distance = [-1 for _ in range(square_size * square_size)]
    distance[finish] = 0

    while workset:
        pos = workset.popleft()

        # Up
        neighbor = pos - square_size
        if square[neighbor] != "#":
            if distance[neighbor] == -1:
                distance[neighbor] = distance[pos] + 1
                workset.append(neighbor)

        # Down
        neighbor = pos + square_size
        if square[neighbor] != "#":
            if distance[neighbor] == -1:
                distance[neighbor] = distance[pos] + 1
                workset.append(neighbor)

        # Left
        neighbor = pos - 1
        if square[neighbor] != "#":
            if distance[neighbor] == -1:
                distance[neighbor] = distance[pos] + 1
                workset.append(neighbor)

        # Right
        neighbor = pos + 1
        if square[neighbor] != "#":
            if distance[neighbor] == -1:
                distance[neighbor] = distance[pos] + 1
                workset.append(neighbor)

    return distance


def a_star[T: Hashable](
    start_state: tuple[T, ...],
    final_state: tuple[T, ...],
    transitions: list[dict[T, list[T]]],
    distance_weight_func: Callable[[tuple[T, ...]], int],
) -> int:
    square_amount = len(transitions)

    distance = {start_state: 0}

    workset = [(distance_weight_func(start_state), start_state)]

    while workset:
        _, state = heappop(workset)
        if state == final_state:
            return distance[state]

        for i in range(4):
            new_state = tuple(map(lambda x: transitions[x][state[x]][i], range(square_amount)))
            new_distance = distance[state] + 1
            if distance.get(new_state, 1 << 128) > new_distance:
                heappush(workset, (new_distance + distance_weight_func(new_state), new_state))
                distance[new_state] = new_distance

    raise RuntimeError


def task1() -> int:
    regions = load_input()
    total_product = 1
    for _, square_size, region in regions:
        region_sum = 0
        for square in region:
            distance = square_to_distance_map(square, square_size)
            path_length = distance[square_size + 1]
            region_sum += path_length
        total_product *= region_sum

    return total_product


def task2() -> int:
    regions = load_input()
    total_product = 1
    for square_amount, square_size, region in regions:
        start_state = (square_size + 1,) * square_amount
        final_state = ((square_size - 1) * square_size - 2,) * square_amount
        distances = [square_to_distance_map(square, square_size) for square in region]

        def distance_weight_func(state: tuple[int, ...]) -> int:
            max_value = 0
            for i in range(square_amount):  # noqa: B023
                max_value = max(max_value, distances[i][state[i]])  # noqa: B023
            return max_value

        path_length = a_star(
            start_state,
            final_state,
            list(map(lambda x: square_to_transitions(x, square_size), region)),
            distance_weight_func,
        )
        total_product *= path_length

    return total_product


def load_input() -> list[tuple[int, int, list[str]]]:
    with open(input_file, encoding="utf-8") as inp:
        regions: list[tuple[int, int, list[str]]] = []

        for i, region in enumerate(inp.read().split("\n\n")):
            region_grid = list(map(list, region.splitlines()))

            square_size = len(region_grid)
            square_amount = len(region_grid[0]) // (square_size - 1)

            regions.append((square_amount, square_size, []))

            for j in range(square_amount):
                square_start = j * (square_size - 1)
                regions[i][2].append(
                    "".join(
                        "".join(line[square_start : square_start + square_size])
                        for line in region_grid
                    )
                )

        return regions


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
