"""Verify a proposed solution against a Sudoku puzzle."""

from dataclasses import dataclass

from app.core.board import BOARD_SIZE, Board, validate_board


@dataclass(frozen=True)
class VerificationResult:
    valid: bool
    message: str


def verify_solution(puzzle: Board, solution: Board) -> VerificationResult:
    """
    Check whether solution is a completed, valid solution to puzzle.

    Both boards must be 9×9 lists of integers. The puzzle may contain
    zeros for empty cells; the proposed solution must be complete.
    """
    try:
        validate_board(puzzle)
    except (ValueError, TypeError) as error:
        return VerificationResult(
            valid=False,
            message=f"Invalid puzzle: {error}",
        )

    try:
        validate_board(solution)
    except (ValueError, TypeError) as error:
        return VerificationResult(
            valid=False,
            message=f"Invalid solution: {error}",
        )

    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            if solution[row][col] == 0:
                return VerificationResult(
                    valid=False,
                    message=(
                        f"The solution is incomplete: row {row + 1}, "
                        f"column {col + 1} is empty."
                    ),
                )

            clue = puzzle[row][col]

            if clue != 0 and solution[row][col] != clue:
                return VerificationResult(
                    valid=False,
                    message=(
                        f"The original clue at row {row + 1}, "
                        f"column {col + 1} was changed."
                    ),
                )

    return VerificationResult(
        valid=True,
        message="The board is a valid solution to the puzzle.",
    )