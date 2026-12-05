import re
from collections.abc import Iterable
from functools import cache
from itertools import count
from pathlib import Path
from typing import Callable

__location__ = Path(__file__).parent.resolve()
input_file = __location__ / "input.txt"


def function_oct(number: int) -> int:
    return int(f"{number:o}")


def function_div_curry(divisor: int) -> Callable[[int], int]:
    def function_div(number: int) -> int:
        return number // divisor

    return function_div


def function_mul_curry(multiplicand: int) -> Callable[[int], int]:
    def function_mul(number: int) -> int:
        return number * multiplicand

    return function_mul


def function_replace_curry(original_digit: str, replacement_digit: str) -> Callable[[int], int]:
    def function_replace(number: int) -> int:
        return int(str(number).replace(original_digit, replacement_digit))

    return function_replace


def function_append_curry(appended_digit: int) -> Callable[[int], int]:
    def function_append(number: int) -> int:
        return number * 10 + appended_digit

    return function_append


def buttons_to_functions(buttons: Iterable[str]) -> list[Callable[[int], int]]:
    functions: list[Callable[[int], int]] = []
    for button in buttons:
        if button == "oct":
            functions.append(function_oct)

        elif button == "bksp":
            functions.append(function_div_curry(10))

        elif m := re.fullmatch(r"(\d)->(\d)", button):
            functions.append(function_replace_curry(m.group(1), m.group(2)))

        elif m := re.fullmatch(r"\*(\d)", button):
            functions.append(function_mul_curry(int(m.group(1))))

        elif m := re.fullmatch(r"/(\d)", button):
            functions.append(function_div_curry(int(m.group(1))))

        elif m := re.fullmatch(r"(\d)", button):
            functions.append(function_append_curry(int(m.group(1))))

        else:
            raise RuntimeError

    return functions


@cache
def numbers_with_n_buttons(
    start: int, n: int, functions: tuple[Callable[[int], int], ...]
) -> frozenset[int]:
    if n == 0:
        return frozenset((start,))

    numbers: frozenset[int] = frozenset()
    for f in functions:
        next = f(start)
        if next >= 10000:
            next = start
        numbers |= numbers_with_n_buttons(next, n - 1, functions)

    return numbers


def task1() -> int:
    buttons = load_input()
    functions = tuple(buttons_to_functions(buttons))

    numbers: frozenset[int] = frozenset()
    for i in range(4):
        numbers |= numbers_with_n_buttons(0, i, functions)

    return sum(numbers)


def task2() -> int:
    buttons = load_input()
    functions = tuple(buttons_to_functions(buttons))

    numbers: frozenset[int] = frozenset()
    for i in count():
        new_numbers = numbers_with_n_buttons(0, i, functions)
        if new_numbers.issubset(numbers):
            break
        numbers |= new_numbers

    return sum(numbers)


def load_input() -> list[str]:
    with open(input_file, encoding="utf-8") as inp:
        return list(re.findall(r"\[([^]]+)\]", inp.read()))


def main():
    print(task1())
    print(task2())


if __name__ == "__main__":
    main()
