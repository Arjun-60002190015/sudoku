"""Generate puzzles with exactly one solution."""

import random

from app.core.board import get_candidates


def _count(board, limit=2):
    best = None
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                candidates = get_candidates(board, row, col)
                if not candidates:
                    return 0
                if best is None or len(candidates) < len(best[2]):
                    best = (row, col, candidates)
    if best is None:
        return 1
    row, col, candidates = best
    total = 0
    for value in candidates:
        board[row][col] = value
        total += _count(board, limit - total)
        board[row][col] = 0
        if total >= limit:
            break
    return total


def create_puzzle():
    """Shuffle a complete grid, then remove clues while preserving uniqueness."""
    rng = random.SystemRandom()
    groups = list(range(3))
    def shuffled_groups():
        bands = rng.sample(groups, 3)
        return [band * 3 + offset for band in bands for offset in rng.sample(groups, 3)]
    rows, columns = shuffled_groups(), shuffled_groups()
    digits = rng.sample(range(1, 10), 9)
    board = [[digits[(r * 3 + r // 3 + c) % 9] for c in columns] for r in rows]
    positions = rng.sample(range(81), 81)
    clues = 81
    for position in positions:
        if clues <= 36:
            break
        row, col = divmod(position, 9)
        value = board[row][col]
        board[row][col] = 0
        if _count(board) != 1:
            board[row][col] = value
        else:
            clues -= 1
    return board
