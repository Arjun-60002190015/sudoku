"""Find Sudoku moves that follow directly from the rules."""

from dataclasses import dataclass

from app.core.board import BOARD_SIZE, BOX_SIZE, Board, get_candidates


@dataclass(frozen=True)
class Deduction:
    """A forced move and the reason it is valid."""

    row: int
    col: int
    value: int
    reason: str


def find_single_candidate(board: Board) -> Deduction | None:
    """
    Find an empty cell with exactly one allowed value.

    The board must already have been validated.
    Return None if no such cell exists.
    """
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            if board[row][col] != 0:
                continue

            candidates = get_candidates(board, row, col)

            if len(candidates) == 1:
                value = next(iter(candidates))

                return Deduction(
                    row=row,
                    col=col,
                    value=value,
                    reason=(
                        f"Row {row + 1}, column {col + 1} "
                        f"can only contain {value}."
                    ),
                )

    return None


def find_single_position(board: Board) -> Deduction | None:
    """
    Find a digit that has only one possible position in a row,
    column, or 3×3 box.

    The board must already have been validated.
    Return None if no such position exists.
    """
    units: list[tuple[str, list[tuple[int, int]]]] = []

    for row in range(BOARD_SIZE):
        cells = [(row, col) for col in range(BOARD_SIZE)]
        units.append((f"row {row + 1}", cells))

    for col in range(BOARD_SIZE):
        cells = [(row, col) for row in range(BOARD_SIZE)]
        units.append((f"column {col + 1}", cells))

    for box_row in range(0, BOARD_SIZE, BOX_SIZE):
        for box_col in range(0, BOARD_SIZE, BOX_SIZE):
            cells = [
                (row, col)
                for row in range(box_row, box_row + BOX_SIZE)
                for col in range(box_col, box_col + BOX_SIZE)
            ]

            box_number = (
                (box_row // BOX_SIZE) * BOX_SIZE
                + (box_col // BOX_SIZE)
                + 1
            )

            units.append((f"box {box_number}", cells))

    for unit_name, cells in units:
        present = {board[row][col] for row, col in cells}

        for value in range(1, 10):
            if value in present:
                continue

            possible_cells = [
                (row, col)
                for row, col in cells
                if board[row][col] == 0
                and value in get_candidates(board, row, col)
            ]

            if len(possible_cells) == 1:
                row, col = possible_cells[0]

                return Deduction(
                    row=row,
                    col=col,
                    value=value,
                    reason=(
                        f"In {unit_name}, {value} can only go in "
                        f"row {row + 1}, column {col + 1}."
                    ),
                )

    return None