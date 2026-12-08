import re
import time
from datetime import timedelta
from enum import Enum
from pathlib import Path
from queue import SimpleQueue

import networkx as nx
import numpy as np
from networkx.classes.digraph import DiGraph
from numpy._typing._array_like import NDArray

__location__ = Path(__file__).parent.resolve()
input_file = __location__ / "input.txt"


class NodeType(Enum):
    DIRECT = 1
    OFFSET = 2
    BETWEEN = 3


def task1() -> tuple[int, int]:
    graph = load_input1()
    graph: DiGraph[str] = nx.subgraph(graph, nx.ancestors(graph, "SHOVEL") | {"SHOVEL"})

    workset: SimpleQueue[str] = SimpleQueue()

    for n, d in graph.in_degree():
        if d == 0:
            workset.put(n)

    done: set[str] = set()

    while not workset.empty():
        node = workset.get()
        node_type: NodeType = graph.nodes[node]["type"]
        match node_type:
            case NodeType.DIRECT:
                assert graph.in_degree(node) == 0
            case NodeType.OFFSET:
                assert graph.in_degree(node) == 1
                ref_node = next(graph.predecessors(node))
                ref_coords: tuple[int, int] = graph.nodes[ref_node]["coords"]
                offset: tuple[int, int] = graph.nodes[node]["offset"]
                coords: tuple[int, int] = (ref_coords[0] + offset[0], ref_coords[1] + offset[1])
                graph.nodes[node]["coords"] = coords
            case NodeType.BETWEEN:
                assert graph.in_degree(node) == 2
                parents = graph.predecessors(node)
                ref_node1 = next(parents)
                ref_node2 = next(parents)
                ref_coords1: tuple[int, int] = graph.nodes[ref_node1]["coords"]
                ref_coords2: tuple[int, int] = graph.nodes[ref_node2]["coords"]
                coords: tuple[int, int] = (
                    (ref_coords1[0] + ref_coords2[0]) // 2,
                    (ref_coords1[1] + ref_coords2[1]) // 2,
                )
                graph.nodes[node]["coords"] = coords
            case _:
                raise RuntimeError

        done.add(node)

        for succ in graph.successors(node):
            if all(p in done for p in graph.predecessors(succ)):
                workset.put(succ)

    return graph.nodes["SHOVEL"]["coords"]


def task2() -> tuple[int, int]:
    equation, vector, indices = load_input2()

    solution, _, _, _ = np.linalg.lstsq(equation, vector)

    solution: NDArray[np.float64] = np.rint(solution)

    x = int(solution[indices["X_X"]])  # pyright: ignore[reportAny]
    y = int(solution[indices["X_Y"]])  # pyright: ignore[reportAny]

    return x, y


def load_input1() -> DiGraph[str]:
    with open(input_file, encoding="utf-8") as inp:
        graph: DiGraph[str] = nx.DiGraph()
        seen_nodes: set[str] = set()
        for line in inp.read().splitlines():
            if m := re.fullmatch(r"([A-Z]+) is at (\d+),(\d+)", line):
                node = m.group(1)
                x = int(m.group(2))
                y = int(m.group(3))
                graph.add_node(node)
                graph.nodes[node]["type"] = NodeType.DIRECT
                graph.nodes[node]["coords"] = (x, y)
                seen_nodes.add(node)
                continue

            if m := re.fullmatch(r"([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)", line):
                node = m.group(1)
                x_offset = int(m.group(2))
                y_offset = int(m.group(3))
                reference_node = m.group(4)
                graph.add_node(node)
                graph.nodes[node]["type"] = NodeType.OFFSET
                graph.nodes[node]["offset"] = (x_offset, y_offset)
                graph.add_edge(reference_node, node)
                seen_nodes.add(node)
                continue

            if m := re.fullmatch(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
                node = m.group(1)
                reference_node1 = m.group(2)
                reference_node2 = m.group(3)
                graph.add_node(node)
                graph.nodes[node]["type"] = NodeType.BETWEEN
                graph.add_edge(reference_node1, node)
                graph.add_edge(reference_node2, node)
                seen_nodes.add(node)
                continue

        # print([n for n in graph.nodes if n not in seen_nodes])

        return graph


def load_input2():
    with open(input_file, encoding="utf-8") as inp:
        text = inp.read()
        lines = text.splitlines()

        positions: set[str] = set(re.findall(r"[A-Z]+", text))
        variables = set(f"{pos}_{suffix}" for suffix in ("X", "Y") for pos in positions)

        equation_count = len(lines) * 2
        variable_count = len(variables)

        indices: dict[str, int] = {
            v: i
            for v, i in zip(
                variables,
                range(variable_count),
                strict=True,
            )
        }

        equations: NDArray[np.float64] = np.zeros((equation_count, variable_count))
        vector: NDArray[np.float64] = np.zeros(equation_count)

        for line_index, line in enumerate(lines):
            if m := re.fullmatch(r"([A-Z]+) is at (\d+),(\d+)", line):
                node = m.group(1)
                x = int(m.group(2))
                y = int(m.group(3))

                equation_index = line_index * 2
                node_x_index = indices[f"{node}_X"]
                equations[equation_index][node_x_index] = 1
                vector[equation_index] = x

                equation_index = line_index * 2 + 1
                node_y_index = indices[f"{node}_Y"]
                equations[equation_index][node_y_index] = 1
                vector[equation_index] = y
                continue

            if m := re.fullmatch(r"([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)", line):
                node = m.group(1)
                x_offset = int(m.group(2))
                y_offset = int(m.group(3))
                reference_node = m.group(4)

                equation_index = line_index * 2
                node_x_index = indices[f"{node}_X"]
                ref_node_x_index = indices[f"{reference_node}_X"]
                equations[equation_index][node_x_index] = 1
                equations[equation_index][ref_node_x_index] = -1
                vector[equation_index] = x_offset

                equation_index = line_index * 2 + 1
                node_y_index = indices[f"{node}_Y"]
                ref_node_y_index = indices[f"{reference_node}_Y"]
                equations[equation_index][node_y_index] = 1
                equations[equation_index][ref_node_y_index] = -1
                vector[equation_index] = y_offset
                continue

            if m := re.fullmatch(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
                node = m.group(1)
                reference_node1 = m.group(2)
                reference_node2 = m.group(3)

                equation_index = line_index * 2
                node_x_index = indices[f"{node}_X"]
                ref1_node_x_index = indices[f"{reference_node1}_X"]
                ref2_node_x_index = indices[f"{reference_node2}_X"]
                equations[equation_index][node_x_index] = 1
                equations[equation_index][ref1_node_x_index] = -0.5
                equations[equation_index][ref2_node_x_index] = -0.5
                vector[equation_index] = 0

                equation_index = line_index * 2 + 1
                node_y_index = indices[f"{node}_Y"]
                ref1_node_y_index = indices[f"{reference_node1}_Y"]
                ref2_node_y_index = indices[f"{reference_node2}_Y"]
                equations[equation_index][node_y_index] = 1
                equations[equation_index][ref1_node_y_index] = -0.5
                equations[equation_index][ref2_node_y_index] = -0.5
                vector[equation_index] = 0
                continue

        return equations, vector, indices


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
