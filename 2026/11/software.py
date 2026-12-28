import time
from datetime import timedelta
from pathlib import Path

__location__ = Path(__file__).parent.resolve()
input_file = __location__ / "input.txt"


def merge_ranges(ranges: list[tuple[int, int]]) -> None:
    ranges.sort()
    for i, (lower, upper) in enumerate(ranges):
        to_pop = 0
        for j in range(i + 1, len(ranges)):
            lower2, upper2 = ranges[j]
            if (
                lower <= lower2 <= upper
                or lower <= upper2 <= upper
                or lower2 <= lower <= upper2
                or lower2 <= upper <= upper2
                or upper + 1 == lower2
                or upper2 + 1 == lower
            ):
                lower = min(lower, lower2)
                upper = max(upper, upper2)
                to_pop += 1
            else:
                break
        ranges[i] = (lower, upper)
        for _ in range(to_pop):
            _ = ranges.pop(i + 1)


def task1() -> int:
    acc: int = 2026
    for line in load_input():
        instruction = line.split(" if ")
        if len(instruction) == 2:
            if not eval(instruction[1]):
                continue
        acc = eval(instruction[0].removeprefix("acc = "))  # pyright: ignore[reportAny]

    return acc


def task2() -> int:
    ranges: list[tuple[int, int]] = [(2026, 2026)]
    for line in reversed(load_input()):
        new_ranges: list[tuple[int, int]] = []
        parts = line.split(" ")
        for old in ranges:
            if parts[3] == "+":
                literal = int(parts[4])
                new = (old[0] - literal, old[1] - literal)
            else:
                literal = int(parts[2])
                new = (literal - old[1], literal - old[0])

            if len(parts) == 9:
                comp_value = int(parts[8])
                if parts[7] == ">":
                    lower, upper = new
                    if lower > comp_value:
                        new_ranges.append(new)
                    elif upper > comp_value:
                        new_ranges.append((comp_value + 1, upper))

                    lower, upper = old
                    if upper <= comp_value:
                        new_ranges.append(old)
                    elif lower <= comp_value:
                        new_ranges.append((lower, comp_value))

                else:
                    lower, upper = new
                    if upper < comp_value:
                        new_ranges.append(new)
                    elif lower < comp_value:
                        new_ranges.append((lower, comp_value - 1))

                    lower, upper = old
                    if lower >= comp_value:
                        new_ranges.append(old)
                    elif upper >= comp_value:
                        new_ranges.append((comp_value, upper))
            else:
                new_ranges.append(new)

        merge_ranges(new_ranges)

        ranges = new_ranges

    amount = 0
    for lower, upper in ranges:
        amount += upper - lower + 1

    return amount


def load_input():
    with open(input_file, encoding="utf-8") as inp:
        return inp.read().splitlines()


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
