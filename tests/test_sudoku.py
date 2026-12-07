import unittest

from app.core.board import get_candidates
from app.core.solver import solve
from app.core.verifier import verify_solution


PUZZLE = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9],
]

SOLUTION = [
    [5, 3, 4, 6, 7, 8, 9, 1, 2],
    [6, 7, 2, 1, 9, 5, 3, 4, 8],
    [1, 9, 8, 3, 4, 2, 5, 6, 7],
    [8, 5, 9, 7, 6, 1, 4, 2, 3],
    [4, 2, 6, 8, 5, 3, 7, 9, 1],
    [7, 1, 3, 9, 2, 4, 8, 5, 6],
    [9, 6, 1, 5, 3, 7, 2, 8, 4],
    [2, 8, 7, 4, 1, 9, 6, 3, 5],
    [3, 4, 5, 2, 8, 6, 1, 7, 9],
]


def copy_board(board):
    return [row.copy() for row in board]


class SudokuTests(unittest.TestCase):
    def test_candidates(self):
        self.assertEqual(get_candidates(PUZZLE, 0, 2), {1, 2, 4})

    def test_solver_finds_a_verified_solution(self):
        puzzle = copy_board(PUZZLE)
        original = copy_board(puzzle)

        result = solve(puzzle)

        self.assertTrue(result.solved)
        self.assertIsNotNone(result.board)
        self.assertTrue(verify_solution(puzzle, result.board).valid)
        self.assertEqual(puzzle, original)  # Solver must not mutate input.
        self.assertGreater(len(result.steps), 0)

    def test_verifier_accepts_correct_solution(self):
        result = verify_solution(PUZZLE, SOLUTION)
        self.assertTrue(result.valid)

    def test_verifier_rejects_incomplete_solution(self):
        incomplete = copy_board(SOLUTION)
        incomplete[0][2] = 0

        result = verify_solution(PUZZLE, incomplete)

        self.assertFalse(result.valid)
        self.assertIn("incomplete", result.message)

    def test_verifier_rejects_duplicate(self):
        invalid = copy_board(SOLUTION)
        invalid[0][2] = 5

        result = verify_solution(PUZZLE, invalid)

        self.assertFalse(result.valid)
        self.assertIn("Duplicate", result.message)

    def test_verifier_rejects_changed_clue(self):
        # Swap 5 and 6 throughout the solution. The resulting board still
        # satisfies Sudoku rules, but it no longer respects the puzzle clues.
        changed = [
            [6 if value == 5 else 5 if value == 6 else value for value in row]
            for row in SOLUTION
        ]

        result = verify_solution(PUZZLE, changed)

        self.assertFalse(result.valid)
        self.assertIn("clue", result.message)

    def test_solver_rejects_duplicate_clues(self):
        invalid = copy_board(PUZZLE)
        invalid[0][2] = 5

        with self.assertRaises(ValueError):
            solve(invalid)

    def test_solver_reports_unsolvable_puzzle(self):
        # This locally valid clue gives the first row a 1, but the puzzle
        # then has no solution.
        unsolvable = copy_board(PUZZLE)
        unsolvable[0][2] = 1

        result = solve(unsolvable)

        self.assertFalse(result.solved)
        self.assertIsNone(result.board)

    def test_solver_handles_backtracking(self):
        puzzle = [
            [8, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 0, 3, 6, 0, 0, 0, 0, 0],
            [0, 7, 0, 0, 9, 0, 2, 0, 0],
            [0, 5, 0, 0, 0, 7, 0, 0, 0],
            [0, 0, 0, 0, 4, 5, 7, 0, 0],
            [0, 0, 0, 1, 0, 0, 0, 3, 0],
            [0, 0, 1, 0, 0, 0, 0, 6, 8],
            [0, 0, 8, 5, 0, 0, 0, 1, 0],
            [0, 9, 0, 0, 0, 0, 4, 0, 0],
        ]

        result = solve(puzzle)

        self.assertTrue(result.solved)
        self.assertTrue(verify_solution(puzzle, result.board).valid)
        self.assertTrue(any(step.action == "guess" for step in result.steps))
        self.assertTrue(any(step.action == "backtrack" for step in result.steps))


if __name__ == "__main__":
    unittest.main()