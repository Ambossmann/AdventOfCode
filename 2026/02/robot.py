from pathlib import Path

__location__ = Path(__file__).parent.resolve()
input_file = __location__ / "input.txt"

waypoints = ("r", "o", "y", "g", "b", "v")
best_order = ("r", "v", "b", "g", "y", "o")


def calculate_distance(program: list[str]) -> int:
    distance = 0
    for instruction in program:
        ins_mod = waypoints.index(instruction)
        additional_distance = (ins_mod - distance) % 6
        if additional_distance == 0:
            additional_distance = 6
        distance += additional_distance
    return distance


def task1() -> int:
    program = load_input()
    return calculate_distance(program)


def task2() -> int:
    program = load_input()
    program.sort(key=best_order.index)
    return calculate_distance(program)


def load_input():
    with open(input_file, encoding="utf-8") as inp:
        return list(inp.read().strip())


def main():
    print(task1())
    print(task2())


if __name__ == "__main__":
    main()
