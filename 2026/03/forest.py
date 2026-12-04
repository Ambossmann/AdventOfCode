from pathlib import Path

__location__ = Path(__file__).parent.resolve()
input_file = __location__ / "input.txt"


def in_grid(width: int, height: int, x: int, y: int) -> bool:
    return 0 <= x < width and 0 <= y < height


def task1() -> int:
    grid = load_input()
    height = len(grid)
    width = len(grid[0])

    squares = 0

    for y_0 in range(height):
        for x_0 in range(width):
            if grid[y_0][x_0] == ".":
                continue

            for y_1 in range(y_0 + 1, height):
                if grid[y_1][x_0] == ".":
                    continue

                x_1 = x_0 + (y_1 - y_0)
                if x_1 >= width:
                    continue

                if grid[y_0][x_1] == ".":
                    continue

                if grid[y_1][x_1] == ".":
                    continue

                squares += 1

    return squares


def task2() -> int:
    grid = load_input()
    height = len(grid)
    width = len(grid[0])

    squares: set[frozenset[tuple[int, int]]] = set()

    for y_0 in range(height):
        for x_0 in range(width):
            if grid[y_0][x_0] == ".":
                continue

            for y_1 in range(height):
                for x_1 in range(x_0 + 1, width):
                    if grid[y_1][x_1] == ".":
                        continue

                    offset_x = x_1 - x_0
                    offset_y = y_1 - y_0

                    x_2 = x_0 - offset_y
                    y_2 = y_0 + offset_x

                    if not in_grid(width, height, x_2, y_2):
                        continue

                    if grid[y_2][x_2] == ".":
                        continue

                    x_3 = x_2 + offset_x
                    y_3 = y_2 + offset_y

                    if not in_grid(width, height, x_3, y_3):
                        continue

                    if grid[y_3][x_3] == ".":
                        continue

                    square = frozenset(((x_0, y_0), (x_1, y_1), (x_2, y_2), (x_3, y_3)))

                    squares.add(square)

    return len(squares)


def load_input():
    with open(input_file, encoding="utf-8") as inp:
        grid = list(map(lambda x: list(x.strip()), inp.readlines()))
        return grid


def main():
    print(task1())
    print(task2())


if __name__ == "__main__":
    main()
