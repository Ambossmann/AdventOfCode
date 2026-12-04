import itertools
from pathlib import Path

__location__ = Path(__file__).parent.resolve()
input_file = __location__ / "input.txt"


def check_barcode_possible_with_len(barcode: str, length: int) -> bool:
    parts = itertools.batched(barcode, length, strict=False)
    pattern = ["?" for _ in range(length)]
    for part in parts:
        for i in range(len(part)):
            if part[i] == "?":
                continue

            if pattern[i] != "?" and pattern[i] != part[i]:
                return False

            pattern[i] = part[i]

    return True


def barcode_instruction_len(barcode: str) -> int:
    for length in range(1, len(barcode) + 1):
        if check_barcode_possible_with_len(barcode, length):
            return length
    raise RuntimeError


def task1() -> int:
    barcodes = load_input()
    total_sum = 0
    for b in barcodes:
        total_sum += barcode_instruction_len(b)
    return total_sum


def task2() -> int:
    barcodes = load_input()
    return barcode_instruction_len("".join(barcodes))


def load_input():
    with open(input_file, encoding="utf-8") as inp:
        barcodes = inp.read().splitlines()
        return barcodes


def main():
    print(task1())
    print(task2())


if __name__ == "__main__":
    main()
