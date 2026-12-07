from pathlib import Path

import networkx as nx
import numpy as np
from networkx.classes.graph import Graph

__location__ = Path(__file__).parent.resolve()
input_file = __location__ / "input.txt"


def get_corners(graph: Graph[str]) -> list[str]:
    degree = graph.degree()
    return list[str](map(lambda x: x[0], filter(lambda x: x[1] == 2, degree)))


def task1() -> int:
    graph = load_input()
    corners = get_corners(graph)
    corner_distances: list[dict[str, int]] = [
        dict(nx.single_source_shortest_path_length(graph, c)) for c in corners
    ]
    for node in graph.nodes:
        if (
            corner_distances[0][node]
            == corner_distances[1][node]
            == corner_distances[2][node]
            == corner_distances[3][node]
        ):
            return int(node)

    raise RuntimeError


def task2() -> tuple[int, int]:
    graph = load_input()
    corners = get_corners(graph)
    upper_left: str = corners[0]
    corner_distances: dict[str, float] = {
        c: nx.shortest_path_length(graph, upper_left, c)
        for c in corners[1:]  # pyright: ignore[reportUnknownMemberType]
    }
    lower_right: str = max(corner_distances)
    upper_right: str = min(corner_distances)
    lower_left = (set(corners) - {upper_left, lower_right, upper_right}).pop()

    x = 0
    y = 0

    left_side = nx.shortest_path(graph, upper_left, lower_left)  # pyright: ignore[reportUnknownMemberType]
    right_side = nx.shortest_path(graph, upper_right, lower_right)  # pyright: ignore[reportUnknownMemberType]

    side_length = len(left_side)

    for y in range(side_length):
        across = nx.shortest_path(graph, left_side[y], right_side[y])  # pyright: ignore[reportUnknownMemberType]
        for x in range(side_length):
            graph.nodes[across[x]]["coords"] = (y, x)

    # https://stackoverflow.com/a/58006772
    src_coords = np.array(list(graph.nodes[str(n)]["coords"] for n in range(1, 4)))
    src_coords = np.vstack((src_coords.T, np.ones((1, 3))))

    dest_coords = np.array(([47, 30], [29, 59], [56, 35]), dtype=float)
    dest_coords = np.vstack((dest_coords.T, np.ones((1, 3))))

    M_rec, _, _, _ = np.linalg.lstsq(src_coords.T, dest_coords.T)
    M_rec = M_rec.T

    solution = M_rec @ np.array([*(graph.nodes["2026"]["coords"]), 1])
    return (int(solution[0]), int(solution[1]))  # pyright: ignore[reportAny]


def load_input() -> Graph[str]:
    with open(input_file, encoding="utf-8") as inp:
        graph: Graph[str] = nx.Graph()
        for line in inp.read().splitlines():
            start, ends = line.split("-")
            for end in ends.split(","):
                _ = graph.add_edge(start, end)
        return graph


def main():
    print(task1())
    print(task2())


if __name__ == "__main__":
    main()
