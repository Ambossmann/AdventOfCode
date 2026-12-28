import time
from collections import deque
from datetime import timedelta
from functools import cache
from pathlib import Path
from typing import NamedTuple

import networkx as nx
from frozendict import frozendict
from networkx.classes.graph import Graph

__location__ = Path(__file__).parent.resolve()
input_file = __location__ / "input.txt"


class RoomDistance(NamedTuple):
    left_top: int | None
    left_right: int | None
    left_bottom: int | None
    top_right: int | None
    top_bottom: int | None
    right_bottom: int | None


def calculate_mundane_length(
    room_id: str, room_size: int, rooms: frozendict[str, tuple[str, str]]
) -> RoomDistance:
    left = room_size * (room_size // 2)
    top = room_size // 2
    right = room_size * (room_size // 2) + room_size - 1
    bottom = room_size * (room_size - 1) + room_size // 2

    mundane_room = rooms[room_id][1]

    def distance_map(start: int):
        workset = deque[int]([start])

        distance: list[int | None] = [None for _ in range(room_size * room_size)]
        distance[start] = 0

        while workset:
            pos = workset.popleft()

            # Up
            neighbor = pos - room_size
            if mundane_room[neighbor] != "#":
                if neighbor >= 0 and distance[neighbor] is None:
                    distance[neighbor] = distance[pos] + 1  # pyright: ignore[reportOptionalOperand]
                    workset.append(neighbor)

            # Down
            neighbor = pos + room_size
            if neighbor < room_size**2 and mundane_room[neighbor] != "#":
                if distance[neighbor] is None:
                    distance[neighbor] = distance[pos] + 1  # pyright: ignore[reportOptionalOperand]
                    workset.append(neighbor)

            # Left
            neighbor = pos - 1
            if mundane_room[neighbor] != "#":
                if distance[neighbor] is None:
                    distance[neighbor] = distance[pos] + 1  # pyright: ignore[reportOptionalOperand]
                    workset.append(neighbor)

            # Right
            neighbor = pos + 1
            if mundane_room[neighbor] != "#":
                if distance[neighbor] is None:
                    distance[neighbor] = distance[pos] + 1  # pyright: ignore[reportOptionalOperand]
                    workset.append(neighbor)

        return distance

    from_left = distance_map(left)
    from_top = distance_map(top)
    from_right = distance_map(right)

    return RoomDistance(
        from_left[top],
        from_left[right],
        from_left[bottom],
        from_top[right],
        from_top[bottom],
        from_right[bottom],
    )


@cache
def calculate_path_length(
    room_id: str, level: int, room_size: int, rooms: frozendict[str, tuple[str, str]]
) -> RoomDistance:
    if level == 0:
        return calculate_mundane_length(room_id, room_size, rooms)

    recursive_room = rooms[room_id][0]

    graph: Graph[tuple[int, int]] = nx.Graph()

    for i in range(room_size**2):
        internal_distance = calculate_path_length(recursive_room[i], level - 1, room_size, rooms)
        left = (i, 0)
        top = (i, 1)
        right = (i, 2)
        bottom = (i, 3)
        graph.add_node(left)
        graph.add_node(top)
        graph.add_node(right)
        graph.add_node(bottom)

        if internal_distance.left_top is not None:
            _ = graph.add_edge(left, top, weight=internal_distance.left_top)
        if internal_distance.left_right is not None:
            _ = graph.add_edge(left, right, weight=internal_distance.left_right)
        if internal_distance.left_bottom is not None:
            _ = graph.add_edge(left, bottom, weight=internal_distance.left_bottom)
        if internal_distance.top_right is not None:
            _ = graph.add_edge(top, right, weight=internal_distance.top_right)
        if internal_distance.top_bottom is not None:
            _ = graph.add_edge(top, bottom, weight=internal_distance.top_bottom)
        if internal_distance.right_bottom is not None:
            _ = graph.add_edge(right, bottom, weight=internal_distance.right_bottom)

        if i % room_size != 0:
            _ = graph.add_edge(left, (i - 1, 2), weight=1)

        if i >= room_size != 0:
            _ = graph.add_edge(top, (i - room_size, 3), weight=1)

        if i % room_size != room_size - 1:
            _ = graph.add_edge(right, (i + 1, 0), weight=1)

        if i < room_size * (room_size - 1):
            _ = graph.add_edge(bottom, (i + room_size, 1), weight=1)

    left = (room_size * (room_size // 2), 0)
    top = (room_size // 2, 1)
    right = (room_size * (room_size // 2) + room_size - 1, 2)
    bottom = (room_size * (room_size - 1) + room_size // 2, 3)

    # if level == 9:
    #     agraph = nx.nx_agraph.to_agraph(graph)
    #     agraph.add_node(left, color="red")
    #     agraph.add_node(right, color="green")
    #     agraph.add_node(top, color="blue")
    #     agraph.add_node(bottom, color="yellow")
    #     agraph.write(__location__ / "graph.dot")

    from_left = nx.single_source_dijkstra_path_length(graph, left)  # pyright: ignore[reportUnknownMemberType]
    from_top = nx.single_source_dijkstra_path_length(graph, top)  # pyright: ignore[reportUnknownMemberType]
    from_right = nx.single_source_dijkstra_path_length(graph, right)  # pyright: ignore[reportUnknownMemberType]

    return RoomDistance(
        int(from_left[top]) if top in from_left else None,
        int(from_left[right]) if right in from_left else None,
        int(from_left[bottom]) if bottom in from_left else None,
        int(from_top[right]) if right in from_top else None,
        int(from_top[bottom]) if bottom in from_top else None,
        int(from_right[bottom]) if bottom in from_right else None,
    )


def task1() -> int:
    room_size, rooms = load_input()

    length = calculate_path_length("T", 9, room_size, rooms).left_right
    if length is None:
        raise RuntimeError
    return length


def task2() -> None:
    pass


def load_input():
    with open(input_file, encoding="utf-8") as inp:
        rooms: dict[str, tuple[str, str]] = {}
        room_size = 0
        for room_data in inp.read().split("\n\n\n"):
            room = room_data[6]
            _, recursive, mundane = room_data.split("\n\n")
            room_size = recursive.find("\n")
            recursive = recursive.replace("\n", "")
            mundane = mundane.replace("\n", "")
            rooms[room] = (recursive, mundane)

        return room_size, frozendict[str, tuple[str, str]](rooms)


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
