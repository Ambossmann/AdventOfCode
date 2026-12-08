import time
from datetime import timedelta
from itertools import count
from pathlib import Path

__location__ = Path(__file__).parent.resolve()
input_file = __location__ / "input.txt"


def task1() -> str:
    seed, start, length = load_input()

    pass_string = seed

    for i in count(1):
        pass_string += pass_string[i - 1 : i + i - 1][::-1]

        if len(pass_string) >= start + length:
            break

    return pass_string[start - 1 : start - 1 + length]


def task2() -> str:
    seed, start, length = load_input()

    start += 100000000000000

    pass_string = seed

    i = 0
    pass_length = 0
    for i in count(1):
        pass_length = len(seed) + (i * (i + 1)) // 2
        # print(i , pass_length)

        if pass_length >= start + length:
            break

    for j in count(1):
        pass_string += pass_string[j - 1 : j + j - 1][::-1]

        if len(pass_string) >= 2 * i:
            break

    rev_start = pass_length - start + 1
    rev_end = pass_length - (start + length) + 1

    rev_pass = ""
    for k in range(i, 0, -1):
        rev_pass += pass_string[k - 1 : k + k - 1]

        if len(rev_pass) >= rev_start:
            break

    return rev_pass[rev_end:rev_start][::-1]


def load_input():
    with open(input_file, encoding="utf-8") as inp:
        seed = inp.readline().split()[-1]
        start = int(inp.readline().split()[-1])
        length = int(inp.readline().split()[-1])

        return seed, start, length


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
