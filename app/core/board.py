"""Core Sudoku board logic."""

from typing import TypeAlias

# A board is a list of 9 rows; each row contains 9 integers.
# 0 represents an empty cell. The digits 1–9 are filled cells.
Board: TypeAlias = list[list[int]]

DIGITS = set(range(1, 10))
BOARD_SIZE = 9
BOX_SIZE = 3

def validate_board(board: Board):
    """
    Check that a board has the correct shape and contains valid clues.

    Raise ValueError if the board is invalid.
    This does not check whether the puzzle has a solution.
    """
    
    if len(board) != BOARD_SIZE:
        raise ValueError(f"Board must have {BOARD_SIZE} rows, got {len(board)}")
    
    for row in board:
        if len(row) != BOARD_SIZE:
            raise ValueError(f"Each row must have {BOARD_SIZE} cells, got {len(row)}")
        
        for value in row:
            if type(value) is not int or value < 0 or value > 9:
                raise ValueError(f"Cell values must be integers between 0 and 9, got {value}")
            
    def check_unit(values: list[int], name: str) -> None:
        filled_values = [value for value in values if value != 0]

        if len(filled_values) != len(set(filled_values)):
            raise ValueError(f"Duplicate digit found in {name}.")

    for row_index in range(BOARD_SIZE):
        check_unit(board[row_index], f"row {row_index + 1}")
    
    for box_row in range(0, BOARD_SIZE, BOX_SIZE):
        for box_col in range(0, BOARD_SIZE, BOX_SIZE):
            box = [
                board[row][col]
                for row in range(box_row, box_row + BOX_SIZE)
                for col in range(box_col, box_col + BOX_SIZE)
            ]
            check_unit(
                box,
                f"box starting at row {box_row + 1}, column {box_col + 1}",
            )
    
def get_candidates(board: Board, row: int, col: int):
    """
    Return the digits that can legally be placed in an empty cell.

    The caller must supply a validated board. Row and column indexes
    start at 0.
    """
    
    if not (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE):
        raise ValueError("Row and column indexes must be between 0 and 8.")

    if board[row][col] != 0:
        raise ValueError("Cell is not empty.")
    
    row_values = set(board[row])
    column_values = {board[r][col] for r in range(BOARD_SIZE)}
    
    # Determine the starting row and column of the 3x3 box that contains the cell.
    box_row_start = (row // BOX_SIZE) * BOX_SIZE
    box_col_start = (col // BOX_SIZE) * BOX_SIZE
    
    # Get the values in the 3x3 box.
    box_values = {
        board[r][c]
        for r in range(box_row_start, box_row_start + BOX_SIZE)
        for c in range(box_col_start, box_col_start + BOX_SIZE)
    }
    
    # Combine the values from the row, column, and box to find used digits.
    used_values = row_values | column_values | box_values

    # Return the digits that are not used.
    return DIGITS - used_values