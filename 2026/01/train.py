import re
from collections import Counter
from math import prod
from pathlib import Path

__location__ = Path(__file__).parent.resolve()
input_file = __location__ / "input.txt"


def task1() -> int:
    ids = load_input()
    counts = Counter(ids)
    return prod(map(lambda x: x[0], counts.most_common(3)))


def task2() -> int:
    ids = load_input()
    counts = Counter(ids)
    return prod(map(lambda x: x[0], counts.most_common()[len(counts) - 3 :]))


def load_input():
    with open(input_file, encoding="utf-8") as inp:
        return list(
            map(
                int,
                re.findall(r"(\d+)", inp.read()),
            )
        )


def main():
    print(task1())
    print(task2())


if __name__ == "__main__":
    main()
