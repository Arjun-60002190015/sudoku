"""Solve a Sudoku puzzle and record the reasoning steps."""

from dataclasses import dataclass, field

from app.core.board import BOARD_SIZE, Board, get_candidates, validate_board
from app.core.deductions import find_single_candidate, find_single_position


@dataclass(frozen=True)
class SolverStep:
    """One action taken during the search."""

    action: str
    row: int
    col: int
    value: int
    reason: str
    depth: int


@dataclass
class SolverResult:
    """The outcome of a solve attempt."""

    solved: bool
    board: Board | None
    steps: list[SolverStep] = field(default_factory=list)


def solve(puzzle: Board) -> SolverResult:
    """
    Find one solution and record deductions, guesses and backtracks.

    Raise ValueError if the input is malformed or has duplicate clues.
    An otherwise valid-looking puzzle may still have no solution.
    """
    validate_board(puzzle)

    # Work on a copy so the caller's original puzzle remains unchanged.
    board = [row.copy() for row in puzzle]
    steps: list[SolverStep] = []

    solved = _search(board, steps, depth=0)

    return SolverResult(
        solved=solved,
        board=board if solved else None,
        steps=steps,
    )


def _search(board: Board, steps: list[SolverStep], depth: int) -> bool:
    """Try to solve the current board, modifying it in place on success."""
    # Remember this call's starting state. If the branch fails, restore it.
    starting_board = [row.copy() for row in board]

    while True:
        # An empty cell with no candidates makes this branch impossible.
        if _has_contradiction(board):
            _restore_board(board, starting_board)
            return False

        deduction = find_single_candidate(board)

        if deduction is None:
            deduction = find_single_position(board)

        if deduction is None:
            break

        board[deduction.row][deduction.col] = deduction.value

        steps.append(
            SolverStep(
                action="deduction",
                row=deduction.row,
                col=deduction.col,
                value=deduction.value,
                reason=deduction.reason,
                depth=depth,
            )
        )

    # No empty cells remain. Every placement respected Sudoku's rules.
    if all(value != 0 for row in board for value in row):
        return True

    # Pick the cell with the fewest candidates to limit branching.
    row, col, candidates = _find_best_cell(board)

    for value in sorted(candidates):
        board[row][col] = value

        steps.append(
            SolverStep(
                action="guess",
                row=row,
                col=col,
                value=value,
                reason=(
                    f"Trying {value} in row {row + 1}, column {col + 1}; "
                    f"the candidates are {sorted(candidates)}."
                ),
                depth=depth,
            )
        )

        if _search(board, steps, depth + 1):
            return True

        # The recursive call restored its starting state, which included
        # this guess. Remove the guess before trying the next candidate.
        board[row][col] = 0

        steps.append(
            SolverStep(
                action="backtrack",
                row=row,
                col=col,
                value=value,
                reason=(
                    f"Trying {value} in row {row + 1}, column {col + 1} "
                    "led to a contradiction. Undo this choice and "
                    "all moves made after it."
                ),
                depth=depth,
            )
        )

    _restore_board(board, starting_board)
    return False


def _has_contradiction(board: Board) -> bool:
    """Check whether an empty cell has no allowed values."""
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            if board[row][col] == 0 and not get_candidates(board, row, col):
                return True

    return False


def _find_best_cell(board: Board) -> tuple[int, int, set[int]]:
    """Return the empty cell with the fewest candidates."""
    best: tuple[int, int, set[int]] | None = None

    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            if board[row][col] != 0:
                continue

            candidates = get_candidates(board, row, col)

            if best is None or len(candidates) < len(best[2]):
                best = (row, col, candidates)

    if best is None:
        raise RuntimeError("No empty cell was found.")

    return best


def _restore_board(board: Board, saved: Board) -> None:
    """Restore a board in place from a saved copy."""
    for row in range(BOARD_SIZE):
        board[row][:] = saved[row]